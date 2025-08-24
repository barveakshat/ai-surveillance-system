# AI Surveillance System - Honeywell Campus Connect Hackathon

🔒 **AI-Powered Surveillance System for Anomaly Detection**

A working prototype that uses computer vision (OpenCV + YOLOv8) to analyze video footage, detect anomalies (motion, loitering, unattended objects), and display alerts on a web-based dashboard.

## 🚀 Features

- **Motion Detection**: Background subtraction for unusual movement detection
- **Object Detection**: YOLOv8-based person and object (bags, backpacks) detection
- **Anomaly Detection**:
  - Unusual movement patterns
  - Loitering in restricted zones
  - Unattended objects
- **Real-time Dashboard**: Streamlit-based web interface with live alerts
- **Alert Logging**: CSV-based logging with timestamps and confidence scores
- **Snapshot Capture**: Automatic image capture for detected anomalies

## 🛠️ Technology Stack

- **Backend**: Python, OpenCV, Ultralytics YOLOv8
- **Frontend**: Streamlit (web dashboard)
- **Data Handling**: Pandas, CSV logging
- **Visualization**: Plotly, Matplotlib
- **Deployment**: Local run (CPU/GPU compatible)

## 📁 Project Structure

```
ai_surveillance_system/
├── backend/
│   ├── main.py                # Entry point for detection loop
│   ├── anomaly_detector.py    # Core CV logic (motion, YOLO, rules)
│   └── requirements.txt       # Python dependencies
├── frontend/
│   └── app.py                 # Streamlit dashboard
├── sample_videos/
│   └── README.md              # Video setup instructions
├── logs/
│   ├── alerts.csv             # CSV log of anomaly events
│   └── snapshots/             # Alert snapshots
└── README.md                  # This file
```

## ⚙️ Prerequisites

- **Python**: 3.8 or higher
- **pip**: Python package installer
- **Video File**: Test video for processing (see sample_videos/README.md)

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Clone or download the project
cd ai_surveillance_system

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r backend/requirements.txt
```

### 2. Add Test Video

1. Place a test video file in the `sample_videos/` directory
2. Rename it to `test.mp4` or the system will auto-detect any video file
3. See `sample_videos/README.md` for detailed instructions

### 3. Run Backend Processing

```bash
# Navigate to backend directory
cd backend

# Run the anomaly detection system
python main.py
```

The backend will:

- Load the YOLOv8 model (first run will download ~6MB model)
- Process the video file
- Display real-time processing with OpenCV window
- Log anomalies to `../logs/alerts.csv`
- Save snapshots to `../logs/snapshots/`

### 4. Run Frontend Dashboard

```bash
# Open new terminal and navigate to frontend directory
cd frontend

# Run Streamlit dashboard
streamlit run app.py
```

The dashboard will open in your browser at `http://localhost:8501`

## 📊 Dashboard Features

- **Real-time Metrics**: Total alerts, today's alerts, critical alerts
- **Interactive Charts**: Alert frequency by hour, event type distribution
- **Live Alerts**: Recent anomaly events with timestamps
- **Alert Snapshots**: Visual evidence of detected anomalies
- **Auto-refresh**: Automatic data updates every 5 seconds

## 🔧 Configuration

### Anomaly Detection Parameters

Edit `backend/anomaly_detector.py` to adjust:

```python
# Motion detection threshold
self.motion_threshold = 5000  # Minimum contour area

# Loitering detection
self.loitering_threshold = 10  # Seconds

# Unattended object detection
self.unattended_distance = 100  # Pixels

# Restricted zones
self.restricted_zones = [
    {'x': 200, 'y': 150, 'width': 200, 'height': 150, 'name': 'Center Zone'}
]
```

### Video Processing Options

In `backend/main.py`:

```python
# Disable video display for faster processing
process_video(video_path, detector, log_file, display_video=False)

# Process specific video file
video_path = '../sample_videos/your_video.mp4'
```

## 🎯 Detection Capabilities

### 1. Motion Detection

- Background subtraction using MOG2
- Contour analysis for movement patterns
- Configurable sensitivity thresholds

### 2. Object Detection

- **Persons**: Human detection with confidence scoring
- **Objects**: Bags, backpacks, suitcases
- **Real-time**: Frame-by-frame processing

### 3. Anomaly Rules

- **Unusual Movement**: Large motion contours
- **Loitering**: Persons in restricted zones > 10 seconds
- **Unattended Objects**: Objects without nearby persons

## 📈 Performance

- **CPU**: ~15-30 FPS on modern CPUs
- **GPU**: ~30-60 FPS with CUDA support
- **Memory**: ~2-4GB RAM usage
- **Storage**: ~10MB for logs and snapshots

## 🐛 Troubleshooting

### Common Issues

1. **"No video file found"**

   - Ensure video file exists in `sample_videos/` directory
   - Check file format (MP4, AVI, MOV, MKV)

2. **"YOLO model download failed"**

   - Check internet connection
   - Manual download: `pip install ultralytics`

3. **"OpenCV window not displaying"**

   - Run on system with display support
   - Use `display_video=False` for headless processing

4. **"Streamlit not loading"**
   - Check if port 8501 is available
   - Try: `streamlit run app.py --server.port 8502`

### Performance Optimization

- **Reduce video resolution** for faster processing
- **Lower frame rate** for real-time applications
- **Use GPU** if available (CUDA support)
- **Adjust detection thresholds** for your use case

## 🔒 Security Considerations

- **Local Processing**: All video processing happens locally
- **No Cloud Dependencies**: Works offline after initial setup
- **Data Privacy**: No video data transmitted externally
- **Log Security**: CSV logs contain only metadata, not video frames

## 🚀 Future Enhancements

- **Multi-camera Support**: Process multiple video streams
- **Advanced Analytics**: Machine learning-based pattern recognition
- **Alert System**: Email/SMS notifications
- **Web Interface**: Flask/FastAPI backend with React frontend
- **Database Integration**: PostgreSQL/MongoDB for persistent storage
- **API Endpoints**: RESTful API for external integrations

## 📝 License

This project is developed for the Honeywell Campus Connect Hackathon.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📞 Support

For issues and questions:

- Check the troubleshooting section
- Review the code comments
- Create an issue in the repository

---

**Happy Hacking! 🎉**

_Built with ❤️ for the Honeywell Campus Connect Hackathon_
