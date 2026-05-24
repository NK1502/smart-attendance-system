# Smart Attendance System

A Python-based smart attendance system that uses face recognition to identify students from a webcam or phone camera and logs attendance to CSV.

## Features

- Register new students from the GUI
- Encode known student faces
- Run live face recognition from a webcam
- Use a phone camera through Windows Phone Link or another virtual webcam
- Mark attendance with student name, date, and time
- Prevent duplicate attendance in one running session
- Store daily logs as CSV files

## Project Structure

```text
smart attendance system/
  src/
    attendance_logger.py
    encode_faces.py
    gui_app.py
    main.py
    register_face.py
  known_faces/
  encodings/
  attendance_logs/
  requirements.txt
  README.md
```

## Requirements

- Windows
- Python 3.10 64-bit
- Webcam, USB camera, or phone camera exposed as a webcam
- CMake and Visual Studio Build Tools for `dlib` if wheels are not available

## Setup

Create and activate a virtual environment:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run the GUI

```powershell
python src\gui_app.py
```

Recommended workflow:

1. Enter the student name.
2. Set the camera index. Use `1` if your phone camera appears as camera 1.
3. Click `Register New Face`.
4. Press `s` in the camera window to save 3-5 clear photos.
5. Click `Encode Known Faces`.
6. Click `Start Attendance`.
7. Press `q` in the OpenCV camera window to stop.

## Command-Line Usage

Register a student:

```powershell
python src\register_face.py --name Navneet --camera 1
```

Encode known faces:

```powershell
python src\encode_faces.py
```

Start attendance:

```powershell
python src\main.py --camera 1
```

Adjust recognition tolerance:

```powershell
python src\main.py --camera 1 --tolerance 0.6
```

## Attendance Output

Daily attendance files are created in `attendance_logs/`.

Example:

```csv
name,date,time
Navneet,2026-05-25,01:54:22
```

## Privacy Note

Real student face images, generated face encodings, and attendance CSV files are ignored by Git using `.gitignore`. Do not upload private student images or real attendance logs to a public repository.

## Deployment Note

This desktop version uses `cv2.VideoCapture`, so it must run on the device that has the camera. A free cloud server cannot directly access another device's webcam through OpenCV.

For use on another device, clone the repository on that device, install the requirements, and run the GUI locally. For a public online demo, build a web version using Streamlit or Hugging Face Spaces with browser image upload or browser webcam support.
