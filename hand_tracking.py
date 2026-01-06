import cv2
import mediapipe as mp
import pyautogui
import time
import numpy as np
from collections import deque
import threading

class GestureController:
    def __init__(self):
        # MediaPipe setup with optimized settings
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=2,
            min_detection_confidence=0.5,  # Reduced for faster detection
            min_tracking_confidence=0.5,   # Reduced for faster tracking
            model_complexity=0             # Use lite model for speed
        )
        self.mp_draw = mp.solutions.drawing_utils
        
        # Game state
        self.current_action = "Neutral"
        self.last_action = "Neutral"
        self.last_action_time = 0
        self.cooldown = 0.15  # Reduced cooldown for faster response
        
        # Gesture history for smoothing (reduced for faster response)
        self.gesture_history = deque(maxlen=2)  # Reduced from 5 to 2
        
        # Statistics
        self.action_counts = {
            "Jump": 0,
            "Slide": 0,
            "Turn Left": 0,
            "Turn Right": 0,
            "Neutral": 0
        }
        
        # Visual feedback
        self.feedback_timer = 0
        self.feedback_duration = 0.3
        
        # Threading for non-blocking key press
        self.action_queue = []
        
    def count_extended_fingers(self, hand_landmarks):
        """Count how many fingers are extended - optimized"""
        fingers_extended = 0
        tips = [4, 8, 12, 16, 20]
        
        # Thumb
        if hand_landmarks.landmark[tips[0]].x < hand_landmarks.landmark[tips[0] - 1].x:
            fingers_extended += 1
        
        # Other fingers
        for tip in tips[1:]:
            if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
                fingers_extended += 1
        
        return fingers_extended
    
    def is_hand_open(self, hand_landmarks):
        """Determine if hand is open (3+ fingers extended)"""
        return self.count_extended_fingers(hand_landmarks) >= 3
    
    def detect_gesture(self, left_open, right_open, has_left, has_right):
        """Detect gesture based on hand states"""
        if has_left and has_right:
            if left_open and right_open:
                return "Jump"
            elif left_open and not right_open:
                return "Turn Left"
            elif not left_open and right_open:
                return "Turn Right"
            else:  # Both closed
                return "Neutral"
        elif has_left or has_right:
            if (has_left and not left_open) or (has_right and not right_open):
                return "Slide"
        
        return "Neutral"
    
    def execute_action_threaded(self, action):
        """Execute action in separate thread for non-blocking"""
        if action == "Jump":
            pyautogui.press('up')
        elif action == "Slide":
            pyautogui.press('down')
        elif action == "Turn Left":
            pyautogui.press('left')
        elif action == "Turn Right":
            pyautogui.press('right')
    
    def execute_action(self, action):
        """Execute keyboard action for the gesture"""
        current_time = time.time()
        
        # Check cooldown
        if current_time - self.last_action_time < self.cooldown:
            return False
        
        # Allow same action to repeat for responsiveness
        # Only block if action happened very recently (within cooldown)
        
        # Execute action immediately in separate thread
        if action != "Neutral":
            threading.Thread(target=self.execute_action_threaded, args=(action,), daemon=True).start()
            self.action_counts[action] += 1
            self.last_action = action
            self.last_action_time = current_time
            self.feedback_timer = current_time
            return True
        
        return False
    
    def draw_hand_state(self, frame, label, is_open, position, is_left=True):
        """Draw hand state visualization - simplified for speed"""
        x, y = position
        color = (0, 255, 0) if is_open else (0, 0, 255)
        
        # Draw circle
        cv2.circle(frame, (x, y), 40, color, -1)
        cv2.circle(frame, (x, y), 40, (255, 255, 255), 2)
        
        # Draw hand icon
        state = "OPEN" if is_open else "CLOSED"
        cv2.putText(frame, state, (x - 35, y + 5),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
    
    def draw_action_display(self, frame, action, w, h):
        """Draw current action in center of screen"""
        current_time = time.time()
        
        # Action color mapping
        action_colors = {
            "Jump": (0, 255, 0),
            "Slide": (0, 165, 255),
            "Turn Left": (255, 0, 0),
            "Turn Right": (0, 0, 255),
            "Neutral": (128, 128, 128)
        }
        
        color = action_colors.get(action, (255, 255, 255))
        
        # Draw background box
        box_height = 80
        box_top = h // 2 - box_height // 2
        
        if current_time - self.feedback_timer < self.feedback_duration:
            alpha = 0.8
        else:
            alpha = 0.2
        
        overlay = frame.copy()
        cv2.rectangle(overlay, (w // 2 - 180, box_top),
                     (w // 2 + 180, box_top + box_height),
                     color, -1)
        cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)
        
        # Draw action text
        text_size = cv2.getTextSize(action, cv2.FONT_HERSHEY_SIMPLEX, 1.8, 3)[0]
        text_x = w // 2 - text_size[0] // 2
        text_y = box_top + box_height // 2 + text_size[1] // 2
        
        cv2.putText(frame, action, (text_x, text_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.8, (255, 255, 255), 3)
    
    def draw_instructions(self, frame, w, h):
        """Draw instruction panel - simplified"""
        panel_height = 180
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, h - panel_height - 10),
                     (450, h - 10), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        instructions = [
            "CONTROLS:",
            "✋ ✋  Both Open → JUMP",
            "✋ ✊  Left Open → TURN LEFT",
            "✊ ✋  Right Open → TURN RIGHT",
            "✊     One Fist → SLIDE",
            "✊ ✊  Both Fist → NEUTRAL"
        ]
        
        y_offset = h - panel_height + 10
        for i, text in enumerate(instructions):
            color = (0, 255, 255) if i == 0 else (255, 255, 255)
            font_scale = 0.6 if i == 0 else 0.45
            thickness = 2 if i == 0 else 1
            
            cv2.putText(frame, text, (20, y_offset + i * 28),
                       cv2.FONT_HERSHEY_SIMPLEX, font_scale, color, thickness)
    
    def draw_statistics(self, frame, w, h, fps):
        """Draw statistics panel"""
        panel_width = 220
        overlay = frame.copy()
        cv2.rectangle(overlay, (w - panel_width - 10, 10),
                     (w - 10, 220), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        # Title
        cv2.putText(frame, "STATISTICS", (w - panel_width + 10, 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        
        # FPS with color indicator
        fps_color = (0, 255, 0) if fps > 25 else (0, 165, 255) if fps > 15 else (0, 0, 255)
        cv2.putText(frame, f"FPS: {int(fps)}", (w - panel_width + 10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, fps_color, 1)
        
        # Response time indicator
        response_ms = int(self.cooldown * 1000)
        cv2.putText(frame, f"Response: {response_ms}ms", (w - panel_width + 10, 85),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 0), 1)
        
        # Action counts
        y_offset = 110
        for action, count in self.action_counts.items():
            if action != "Neutral":
                cv2.putText(frame, f"{action}: {count}",
                           (w - panel_width + 10, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
                y_offset += 25
        
        # Total actions
        total = sum(v for k, v in self.action_counts.items() if k != "Neutral")
        cv2.putText(frame, f"Total: {total}",
                   (w - panel_width + 10, y_offset + 5),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 2)
    
    def run(self):
        """Main loop - optimized for speed"""
        cap = cv2.VideoCapture(0)
        
        # Set lower resolution for faster processing
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 960)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 540)
        cap.set(cv2.CAP_PROP_FPS, 60)  # Request higher FPS
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Minimize buffer lag
        
        # Disable PyAutoGUI pause for instant response
        pyautogui.PAUSE = 0
        
        fps_time = time.time()
        fps = 0
        
        print("=" * 60)
        print("⚡ TEMPLE RUN GESTURE CONTROLLER - ULTRA FAST MODE")
        print("=" * 60)
        print("\n📋 Controls:")
        print("  ✋ ✋  Both hands open → JUMP")
        print("  ✋ ✊  Left open, Right closed → TURN LEFT")
        print("  ✊ ✋  Left closed, Right open → TURN RIGHT")
        print("  ✊     One hand closed → SLIDE")
        print("  ✊ ✊  Both hands closed → NEUTRAL")
        print(f"\n⚡ Response Time: {int(self.cooldown * 1000)}ms")
        print("⚡ Model: Lite (fastest)")
        print("⚡ Threading: Enabled")
        print("\n⌨️  Keyboard:")
        print("  ESC - Exit")
        print("  R   - Reset statistics")
        print("  I   - Toggle instructions")
        print("  + - Decrease cooldown (faster)")
        print("  - - Increase cooldown (slower)")
        print("\n🚀 Ready! Open Temple Run and start playing!")
        print("=" * 60)
        
        show_instructions = True
        
        while True:
            success, frame = cap.read()
            if not success:
                break
            
            frame = cv2.flip(frame, 1)
            h, w, _ = frame.shape
            
            # Convert to RGB (required for MediaPipe)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = self.hands.process(rgb)
            
            # Calculate FPS
            current_time = time.time()
            fps = 1 / (current_time - fps_time)
            fps_time = current_time
            
            # Track hand states
            left_open = False
            right_open = False
            has_left = False
            has_right = False
            
            if result.multi_hand_landmarks and result.multi_handedness:
                for i, hand in enumerate(result.multi_hand_landmarks):
                    label = result.multi_handedness[i].classification[0].label
                    
                    # Draw hand landmarks (simplified for speed)
                    self.mp_draw.draw_landmarks(
                        frame, hand, self.mp_hands.HAND_CONNECTIONS,
                        self.mp_draw.DrawingSpec(color=(0, 255, 0), thickness=1, circle_radius=1),
                        self.mp_draw.DrawingSpec(color=(255, 255, 255), thickness=1)
                    )
                    
                    is_open = self.is_hand_open(hand)
                    
                    if label == "Left":
                        left_open = is_open
                        has_left = True
                        self.draw_hand_state(frame, "LEFT", is_open, (80, 80), True)
                    elif label == "Right":
                        right_open = is_open
                        has_right = True
                        self.draw_hand_state(frame, "RIGHT", is_open, (w - 80, 80), False)
            
            # Detect and execute gesture (minimal smoothing)
            action = self.detect_gesture(left_open, right_open, has_left, has_right)
            self.gesture_history.append(action)
            
            # Ultra-fast smoothing (only 2 frames)
            if len(self.gesture_history) >= 2:
                if self.gesture_history[-1] == self.gesture_history[-2]:
                    action = self.gesture_history[-1]
            
            self.current_action = action
            self.execute_action(action)
            
            # Draw UI elements
            self.draw_action_display(frame, action, w, h)
            if show_instructions:
                self.draw_instructions(frame, w, h)
            self.draw_statistics(frame, w, h, fps)
            
            # Draw minimal cooldown indicator
            if current_time - self.last_action_time < self.cooldown:
                progress = (current_time - self.last_action_time) / self.cooldown
                bar_length = int(180 * progress)
                cv2.rectangle(frame, (w // 2 - 90, h - 35),
                            (w // 2 - 90 + bar_length, h - 25),
                            (0, 255, 255), -1)
            
            # Show response time in corner
            cv2.putText(frame, f"{int(self.cooldown * 1000)}ms", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            
            cv2.imshow("Temple Run Gesture Controller - FAST MODE", frame)
            
            # Key controls (minimal processing)
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC
                break
            elif key == ord('r') or key == ord('R'):
                for k in self.action_counts:
                    self.action_counts[k] = 0
                print("📊 Statistics reset!")
            elif key == ord('i') or key == ord('I'):
                show_instructions = not show_instructions
            elif key == ord('+') or key == ord('='):
                self.cooldown = max(0.05, self.cooldown - 0.05)
                print(f"⚡ Cooldown: {int(self.cooldown * 1000)}ms (faster)")
            elif key == ord('-') or key == ord('_'):
                self.cooldown = min(1.0, self.cooldown + 0.05)
                print(f"⚡ Cooldown: {int(self.cooldown * 1000)}ms (slower)")
        
        cap.release()
        cv2.destroyAllWindows()
        
        # Print final statistics
        print("\n" + "=" * 60)
        print("🏁 GAME SESSION SUMMARY")
        print("=" * 60)
        for action, count in self.action_counts.items():
            if action != "Neutral":
                print(f"  {action}: {count}")
        total = sum(v for k, v in self.action_counts.items() if k != "Neutral")
        print(f"\n  Total Actions: {total}")
        print(f"  Average Response: {int(self.cooldown * 1000)}ms")
        print("=" * 60)

if __name__ == "__main__":
    controller = GestureController()
    controller.run()