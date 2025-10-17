# 📹 Real-Time Object Detection

A responsive web application for real-time object detection using **Flask** and **YOLOv8**. Works seamlessly on desktop and mobile devices.

## ✨ Features

- 🎯 **Real-time object detection** using YOLOv8
- 📱 **Fully responsive design** - works on mobile, tablet, and desktop
- 🎛️ **Adjustable parameters** - confidence threshold and image size
- 🎨 **Modern dark theme** with smooth animations
- 📊 **Visual feedback** with status indicators
- ♿ **Accessibility features** - high contrast and reduced motion support
- 🔧 **Production ready** with deployment configurations

## 🚀 Quick Start

### Local Development

```bash
# Clone the repository
git clone <your-repo-url>
cd Real-Time-Object-Detection

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

### Usage

1. 📷 **Click "Start Camera"** to begin object detection
2. ⚙️ **Adjust settings** - confidence (0.0-1.0) and image size (320-1280)
3. 🛑 **Click "Stop Camera"** to release the webcam
4. 📱 **Works on mobile** - responsive design adapts to all screen sizes

## 📱 Mobile Support

- ✅ Touch-friendly buttons (44px minimum)
- ✅ Responsive layout that adapts to screen size
- ✅ Optimized for iOS and Android browsers
- ✅ Prevents zoom on input focus
- ✅ Works in both portrait and landscape modes

## 🔧 Technical Details

- **Backend**: Flask with threading support
- **AI Model**: YOLOv8 (auto-downloads on first run)
- **Frontend**: Vanilla JavaScript with modern CSS
- **Camera**: OpenCV with WebRTC streaming
- **Responsive**: CSS Grid/Flexbox with media queries

## 🚀 Deployment

This app is ready for deployment on multiple platforms:

### Heroku
```bash
# Install Heroku CLI, then:
heroku create your-app-name
git push heroku main
```

### Render
```bash
# Connect your GitHub repo to Render
# render.yaml is already configured
```

### Railway
```bash
# Connect your GitHub repo to Railway
# Procfile is already configured
```

### PythonAnywhere
```bash
# Upload files and set up WSGI configuration
# Use gunicorn for production
```

## 📋 Requirements

- Python 3.11+
- Webcam access
- Modern browser with WebRTC support
- 2GB+ RAM (for YOLOv8 model)

## ⚠️ Important Notes

- **Camera permissions**: Browser will prompt for webcam access
- **HTTPS required**: Most browsers require HTTPS for camera access in production
- **Model download**: YOLOv8 model (~6MB) downloads automatically on first run
- **Performance**: Adjust `imgsz` parameter if frames are slow (try 480 or 320)
- **Multiple cameras**: Change camera index in `app.py` if needed

## 🛠️ Troubleshooting

### Camera Not Working
- Grant browser camera permissions
- Check if camera is being used by another app
- Try different camera index (0, 1, 2...)

### Slow Performance
- Lower image size (320-480)
- Increase confidence threshold (0.7-0.9)
- Close other browser tabs

### Mobile Issues
- Use HTTPS (required for camera on mobile)
- Ensure stable internet connection
- Try landscape mode for better view

## 📄 License

MIT License - feel free to use in your projects!

## 🤝 Contributing

Pull requests welcome! Please ensure responsive design principles are maintained.
