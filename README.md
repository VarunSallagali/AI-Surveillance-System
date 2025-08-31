# AI Surveillance System

A comprehensive AI-powered surveillance system that uses computer vision for object detection and anomaly detection in real-time video streams.

## 🚀 Features

- **Real-time Object Detection**: Using YOLOv8 for accurate object recognition
- **Multi-Object Tracking**: Persistent tracking across video frames
- **Advanced Anomaly Detection**:
  - Loitering detection with configurable time and distance thresholds
  - Object abandonment detection for suspicious items
  - Unusual movement pattern detection
- **Web Dashboard**: Real-time monitoring interface with WebSocket updates
- **Configurable Parameters**: Easy adjustment of detection thresholds and model settings
- **Performance Optimized**: Efficient processing for real-time applications

## 📋 Requirements

- Python 3.8+
- OpenCV 4.7+
- PyTorch 1.13+
- CUDA support (optional, for GPU acceleration)

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd AI-Surveillance-System
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Download YOLOv8 model weights**
   - Models will be downloaded automatically on first run
   - Supported models: yolov8n.pt, yolov8s.pt, yolov8m.pt, yolov8l.pt, yolov8x.pt

## 🚀 Usage

### Quick Start
```bash
python run.py
```

### Configuration
Edit `config/config.yaml` to customize:
- Model parameters (confidence thresholds, IOU thresholds)
- Anomaly detection settings
- Video stream configuration
- Dashboard settings

### Running Tests
```bash
python -m pytest tests/
```

## 📁 Project Structure

```
AI-Surveillance-System/
├── config/                 # Configuration files
├── data/                   # Data storage
│   ├── input/             # Input video files
│   ├── models/            # Trained models
│   └── output/            # Output and logs
├── notebooks/             # Jupyter notebooks for analysis
├── src/                   # Source code
│   ├── anomalies/         # Anomaly detection algorithms
│   ├── dashboard/         # Web dashboard
│   ├── detection/         # Object detection and tracking
│   └── utils/            # Utility functions
├── tests/                 # Unit tests
├── main.py               # Main application logic
├── run.py                # Application entry point
└── requirements.txt       # Python dependencies
```

## 🔧 Configuration

### Model Configuration (`config/model_config.yaml`)
- YOLO model selection and parameters
- Object class filtering
- Performance optimization settings

### System Configuration (`config/config.yaml`)
- Anomaly detection thresholds
- Video stream parameters
- Dashboard settings

## 📊 Dashboard

Access the web dashboard at `http://localhost:5000` to:
- View real-time video feed
- Monitor detection statistics
- Review anomaly alerts
- Adjust system parameters

## 🧪 Testing

Run comprehensive tests:
```bash
# Run all tests
python -m pytest

# Run specific test modules
python -m pytest tests/test_detection.py
python -m pytest tests/test_anomalies.py
python -m pytest tests/test_dashboard.py
```

## 📈 Performance

- **Real-time Processing**: Optimized for 30+ FPS on modern hardware
- **GPU Acceleration**: CUDA support for faster inference
- **Memory Efficient**: Optimized memory usage for long-running sessions

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues and questions:
- Check the documentation
- Review existing issues
- Create a new issue with detailed information