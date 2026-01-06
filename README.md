# Hand Gesture (MediaPipe) Project 👋🖐️

Welcome! This small project demonstrates hand gesture tracking using MediaPipe + OpenCV. It's intended to be friendly for contributors and easy to run on Windows. 😄

**Folder of note**
- `mp310/` — an included Python 3.10 virtual environment for Windows. You may use it directly or create a fresh venv.

## Quick setup (Windows) ⚙️

1) Use the included virtual environment

PowerShell:

```powershell
.\mp310\Scripts\Activate.ps1
# or for cmd.exe:
.\mp310\Scripts\activate.bat
```

2) Or create a new virtual environment (recommended if you want a clean environment)

```powershell
# create
python -m venv .venv
# Hand Gesture Tracking — MediaPipe + OpenCV ✋🤖

A concise, production-minded demo for hand gesture detection built with MediaPipe and OpenCV. This repository is prepared for Windows development and includes an optional Python 3.10 virtual environment for convenience.

## Highlights
- ✅ Clear example to run and extend
- ✅ Uses MediaPipe for robust hand landmark detection
- ✅ Includes an optional Windows venv (`mp310/`) for a quick start

## Prerequisites
- Python 3.10 (recommended)
- pip

## Included virtual environment
- `mp310/` — prebuilt Python 3.10 virtual environment for Windows. Use it to avoid reinstalling packages, or create a fresh virtual environment for development.

## Quick setup (Windows) ⚙️

1) Activate the included environment (PowerShell):

```powershell
.\mp310\Scripts\Activate.ps1
# (cmd.exe)
.\mp310\Scripts\activate.bat
```

2) Create and activate a fresh virtual environment (recommended for development):

```powershell
# create
python -m venv .venv
# activate (PowerShell)
.\.venv\Scripts\Activate.ps1
# or (cmd)
.\.venv\Scripts\activate.bat
```

3) Install dependencies

```powershell
# preferred: use a pinned requirements file
pip install -r requirements.txt
# or install core packages directly
pip install mediapipe opencv-python numpy pyautogui pillow sounddevice
```

## Run

```powershell
python hand_tracking.py
# debug mode
python debug_mp.py
```

## Development notes
- Use a fresh `.venv` for active development to keep environments isolated.
- If you encounter wheel or binary errors, ensure your Python version is 3.10 and matches your OS architecture (x64).

## Contributing
- Contributions are welcome. Please open an issue to discuss larger changes or submit a small PR for documentation or bug fixes.

## Further improvements
- I can generate a `requirements.txt` pinned to exact versions from the included `mp310` environment.
- I can add CI, a CONTRIBUTING.md, or screenshots/GIFs for a nicer GitHub landing page.

Questions or changes? Open an issue — happy to help. ✨