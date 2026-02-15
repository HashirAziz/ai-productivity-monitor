# AI Productivity Monitor

A Python-based real-time system that detects when you're looking at your phone using computer vision and triggers a "punishment mode" to help maintain focus.

## 🎯 Features

- **Real-time Phone Detection**: Uses YOLOv8 for accurate mobile phone detection
- **Gaze Tracking**: MediaPipe-powered facial landmark detection and 3D gaze estimation
- **Smart Intersection Logic**: Geometric calculations to determine if gaze is directed at detected phone
- **Punishment Mode**: Automated response after 2 seconds of phone-gazing
  - Locks Windows screen
  - Sets volume to maximum
  - Plays alarm audio/video
  - Automatically stops when you look away

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Webcam
- Windows 10/11
- FFmpeg (for audio/video playback)

### Installation

```powershell
# Clone the repository
git clone https://github.com/yourusername/ai-productivity-monitor.git
cd ai-productivity-monitor

# Create virtual environment
python -m venv venv
venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### Usage

```powershell
# Basic run (2 second delay, no audio/video)
python main.py

# With audio punishment
python main.py --audio media/alarm.mp3

# With video punishment
python main.py --video media/warning.mp4

# Custom delay (3 seconds)
python main.py --delay 3.0

# All options
python main.py --camera 0 --delay 2.0 --audio media/alarm.mp3
```

## 📁 Project Structure

```
ai-productivity-monitor/
├── main.py                    # Main application entry point
├── phone_detector.py          # YOLOv8 phone detection module
├── gaze_estimator.py          # MediaPipe gaze estimation module
├── gaze_phone_detector.py     # Gaze-phone intersection logic
├── punishment_mode.py         # Punishment actions handler
├── requirements.txt           # Python dependencies
├── .gitignore                # Git ignore rules
└── media/                    # Place your audio/video files here
    ├── alarm.mp3
    └── warning.mp4
```

## 🔧 How It Works

1. **Phone Detection**: YOLOv8 continuously scans webcam feed for mobile phones
2. **Face Tracking**: MediaPipe detects facial landmarks in real-time
3. **Gaze Estimation**: Calculates 3D gaze vector from nose position and face orientation
4. **Intersection Detection**: Geometric algorithms check if gaze ray intersects phone bounding box
5. **Timing**: Monitors continuous gaze duration (default: 2 seconds)
6. **Punishment Activation**: When threshold exceeded:
   - Screen locks via Windows API
   - Volume maximized via pycaw
   - Media playback via ffplay
7. **Auto-Deactivation**: Stops when gaze shifts away from phone

## 🛠️ Technical Details

### Technologies
- **YOLOv8** (Ultralytics): Object detection
- **MediaPipe**: Facial landmark detection
- **OpenCV**: Computer vision operations
- **NumPy**: Numerical computations
- **pycaw**: Windows audio control
- **ctypes**: Windows API integration

### Key Algorithms
- Point-to-line distance calculation for gaze-object intersection
- 3D vector projection for head pose estimation
- Bounding box corner analysis for accuracy
- Temporal smoothing to reduce false positives

## ⚙️ Configuration

### Command Line Arguments
- `--camera`: Camera device index (default: 0)
- `--delay`: Punishment delay in seconds (default: 2.0)
- `--audio`: Path to audio file for punishment
- `--video`: Path to video file for punishment

### Customization
Edit the source files to adjust:
- Detection confidence thresholds
- Gaze intersection distance tolerance
- Punishment actions
- Visual feedback

## 🎮 Controls

- Press `q` in the camera window to quit
- Look away from phone to stop punishment
- Close window to exit application

## 📋 Requirements

```
opencv-python>=4.8.0
mediapipe>=0.10.0
ultralytics>=8.0.0
numpy>=1.24.0
pycaw>=20230407
comtypes>=1.2.0
```

## ⚠️ Notes

- First run downloads YOLOv8 model (~6MB) and MediaPipe face landmarker (~3MB)
- Requires administrator privileges for screen lock functionality
- Place punishment media files in `/media` folder
- Lower `--delay` values = stricter monitoring
- Ensure good lighting for optimal face detection

## 🤝 Contributing

Contributions welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- YOLOv8 by Ultralytics
- MediaPipe by Google
- OpenCV community

## ⚡ Performance Tips

- Use GPU acceleration if available (CUDA-enabled PyTorch)
- Adjust camera resolution for better performance
- Lower detection confidence for faster processing
- Use lighter YOLOv8 model variant (yolov8n)

## 🐛 Troubleshooting

**Camera not detected**: Check camera index with `--camera 1` or `--camera 2`

**Model download fails**: Manually download models and place in project root

**Screen lock doesn't work**: Run PowerShell as Administrator

**No audio**: Install FFmpeg and add to PATH

## 📞 Support

For issues, questions, or suggestions, please open an issue on GitHub.

---

Made with ☕ for better productivity