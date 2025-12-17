<div align="center">

# 🖐️ Real-Time Gesture Detection System

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.8+-green.svg?style=for-the-badge&logo=opencv&logoColor=white)](https://opencv.org)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10+-orange.svg?style=for-the-badge&logo=google&logoColor=white)](https://mediapipe.dev)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.15+-red.svg?style=for-the-badge&logo=tensorflow&logoColor=white)](https://tensorflow.org)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)

**Advanced real-time hand gesture recognition with emotion detection using computer vision and deep learning**

[Features](#-features) • [Demo](#-demo) • [Installation](#-installation) • [Usage](#-usage) • [Gestures](#-supported-gestures) • [Contributing](#-contributing)

</div>

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🖐️ **Multi-Hand Detection** | Simultaneously track both hands with individual finger analysis |
| 🎯 **21 Landmark Tracking** | Precise hand landmark detection using MediaPipe |
| 😊 **Emotion Recognition** | Real-time facial emotion detection (happy, sad, angry, etc.) |
| 📊 **Finger Analysis** | Individual finger extension status with visual indicators |
| 🎨 **Professional UI** | Clean visualization with color-coded hand tracking |
| ⚡ **Real-Time Performance** | Optimized for smooth 30+ FPS processing |
| 📷 **Depth Camera Support** | Optional Intel RealSense depth integration |

---

## 🎬 Demo

<div align="center">

### Hand Gesture Recognition in Action

```
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│     ╭─────────────────╮         ╭─────────────────╮        │
│     │ OPEN PALM 99%   │         │ PEACE ✌️ 97%    │        │
│     │ [Right]         │         │ [Left]          │        │
│     │ Fingers: 5/5    │         │ Fingers: 2/5    │        │
│     │ T:1 I:1 M:1 R:1 │         │ T:0 I:1 M:1 R:0 │        │
│     ╰─────────────────╯         ╰─────────────────╯        │
│                                                             │
│              🖐️                        ✌️                   │
│                                                             │
│     ┌─────────────────────────────────────────────┐        │
│     │ Hands Detected: 2/2  |  Emotion: HAPPY 😊   │        │
│     └─────────────────────────────────────────────┘        │
└─────────────────────────────────────────────────────────────┘
```

</div>

---

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- Webcam or USB camera
- (Optional) Intel RealSense depth camera

### Quick Start

```bash
# Clone the repository
git clone https://github.com/KaranKumarMa/Gesture_tracking.git
cd Gesture_tracking

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
.\venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python run_all.py
```

### Troubleshooting Installation

If you encounter issues with TensorFlow or MediaPipe:

```bash
# Upgrade pip first
pip install --upgrade pip

# Install packages one by one if needed
pip install opencv-python
pip install mediapipe
pip install tensorflow
pip install fer
```

---

## 📖 Usage

### Basic Usage

```bash
python run_all.py
```

### Controls

| Key | Action |
|-----|--------|
| `Q` | Quit application |
| `ESC` | Exit |

### Command Line Options

```bash
# Run with debug mode
python debug_detection.py

# Test webcam only
python test_webcam.py

# Test gesture detection
python test_gesture_detection.py
```

---

## 🤟 Supported Gestures

<div align="center">

| Gesture | Fingers | Visual |
|---------|---------|--------|
| **Fist** | 0 | ✊ |
| **One** | 1 (Index) | ☝️ |
| **Two** | 2 (Index + Middle) | ✌️ |
| **Three** | 3 | 🤟 |
| **Four** | 4 | 🖖 |
| **Open Palm** | 5 | 🖐️ |
| **Thumbs Up** | Thumb only | 👍 |
| **Rock** | Index + Pinky | 🤘 |
| **OK Sign** | Thumb + Index circle | 👌 |
| **Pointing** | Index extended | 👆 |

</div>

---

## 🏗️ Project Structure

```
Gesture_tracking/
├── 📄 run_all.py              # Main application entry point
├── 📄 gesture_enhanced.py     # Enhanced gesture detection algorithms
├── 📄 gesture.py              # Base gesture recognition
├── 📄 face.py                 # Emotion detection module
├── 📄 webcam.py               # Camera handling utilities
├── 📄 depth_config.py         # Depth camera configuration
├── 📄 hand_landmarks.py       # Hand landmark utilities
├── 📄 debug_detection.py      # Debugging tools
├── 📄 test_*.py               # Test scripts
├── 📄 requirements.txt        # Python dependencies
├── 📄 .gitignore              # Git ignore rules
└── 📄 README.md               # This file
```

---

## 🔧 Technical Details

### Detection Algorithm

The system uses a **hybrid detection approach**:

1. **Y-Axis Detection**: Checks if fingertip is above PIP joint
   ```python
   y_extended = tip.y < pip.y
   ```

2. **Distance Ratio**: Calculates tip-to-MCP vs PIP-to-MCP distance
   ```python
   ratio = tip_mcp_dist / pip_mcp_dist > 1.3
   ```

3. **Thumb Detection**: Special X-axis handling for mirrored frames
   ```python
   # Left hand: thumb extends right in mirrored view
   # Right hand: thumb extends left in mirrored view
   ```

### Model Configuration

```python
mp_hands.Hands(
    model_complexity=1,      # Full model (more accurate)
    max_num_hands=2,         # Dual hand support
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6
)
```

---

## 🎨 Visualization Features

- **Color-coded hands**: Green (Right), Blue (Left)
- **Skeleton overlay**: Red joints, white connections
- **Finger indicators**: `T:1 I:1 M:1 R:1 P:1` format
- **Confidence scores**: Percentage display for gestures
- **Emotion overlay**: Real-time facial emotion with emoji

---

## 📊 Performance

| Metric | Value |
|--------|-------|
| FPS | 30+ on modern hardware |
| Latency | <50ms |
| Detection Accuracy | ~95% |
| Hands Supported | 2 simultaneous |

---

## 🛠️ Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| OpenCV | 4.8+ | Image processing |
| MediaPipe | 0.10+ | Hand landmark detection |
| TensorFlow | 2.15+ | Deep learning backend |
| FER | 22.5+ | Emotion recognition |
| NumPy | 1.24+ | Numerical operations |

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Author

**Karan Kumar Mahato**

- GitHub: [@KaranKumarMa](https://github.com/KaranKumarMa)

---

## 🙏 Acknowledgments

- [MediaPipe](https://mediapipe.dev/) for hand tracking
- [TensorFlow](https://tensorflow.org/) for ML framework
- [FER](https://github.com/justinshenk/fer) for emotion detection
- [OpenCV](https://opencv.org/) for computer vision

---

<div align="center">

**⭐ Star this repo if you find it helpful!**

Made with ❤️ by Karan Kumar Mahato

</div>
