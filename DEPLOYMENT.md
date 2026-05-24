# Deployment Guide

## Best Option for Real Attendance

Run the app locally on the device that has the camera.

```powershell
git clone https://github.com/NK1502/smart-attendance-system.git
cd "smart-attendance-system"
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src\gui_app.py
```

This is the correct deployment style for classroom or lab use because OpenCV needs direct access to the local webcam.

## Free Online Demo Options

Cloud platforms can host a demo UI, but the current desktop OpenCV app cannot directly use your laptop or phone camera from the cloud.

Recommended free demo paths:

- Streamlit Community Cloud: good for a simple web interface connected to GitHub.
- Hugging Face Spaces: good for ML demos and supports Streamlit or Docker.

For a web demo, create a separate app that accepts uploaded images or uses a browser webcam component, then runs recognition on submitted frames.

## Why the Current App Is Local

`cv2.VideoCapture(0)` reads camera hardware attached to the machine running Python. If Python runs on a cloud server, it sees the cloud server's hardware, not your phone or laptop camera.
