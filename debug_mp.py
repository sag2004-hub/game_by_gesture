import mediapipe as mp

print("MediaPipe file:", mp.__file__)
print("MediaPipe type:", type(mp))
print("Has solutions:", hasattr(mp, "solutions"))
print("Attributes:", dir(mp))
