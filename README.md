# 🖱️ AI Virtual Mouse

A high-performance, production-ready Virtual Mouse system using Computer Vision. Control your cursor, click, and navigate your OS using only hand gestures caught via your webcam.

## 🚀 Key Features
- **Senior-Level Architecture**: Modular Python class implementation.
- **LERP Smoothing**: Advanced linear interpolation filters out hand jitters for professional precision.
- **Edge-to-Edge Reach**: Interaction-zone clamping allows full-screen reach with minimal hand movement.
- **Gesture Control**:
  - ☝️ **Move**: Extend Index Finger.
  - 🤏 **Left Click**: Pinch Index + Thumb.
  - 🫰 **Right Click**: Pinch Middle + Thumb.

## 🛠️ Installation

### 1. Prerequisites
- **Python 3.12 (Mandatory)**: MediaPipe does not support Python 3.13+.
- **Webcam**: Standard internal or USB webcam.

### 2. Setup Environment
```bash
# A dedicated Python 3.12 environment has been pre-configured for you.
# To activate manually:
.\.venv312\Scripts\activate

# Or simply run the project using:
.\run.bat
```

## 🖥️ Usage
Execute the main script:
```bash
python virtual_mouse.py
```

- Move your index finger to control the cursor.
- Pinch your fingers to click.
- Press **'q'** to exit the application.
- **Safety**: Move your physical mouse to the top-left corner of the screen to trigger the Failsafe protection if needed.

## ⚙️ Configuration
You can adjust the following variables in `virtual_mouse.py`:
- `smoothening`: Increase for more stability, decrease for higher response speed (Default: 7).
- `frame_reduction`: Adjust the size of the interaction zone (Default: 100px).
- `click_threshold`: Sensitivity of the pinch gesture (Default: 30px).

## ⚖️ License
MIT License.
