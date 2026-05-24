from __future__ import annotations

import argparse
import pickle
from pathlib import Path

import cv2
import face_recognition
import numpy as np

from attendance_logger import AttendanceLogger


WINDOW_NAME = "Smart Attendance System"


def load_known_faces(encodings_path: Path) -> tuple[list[str], list]:
    if not encodings_path.exists():
        raise FileNotFoundError(
            f"Could not find {encodings_path}. Run python src\\encode_faces.py first."
        )

    with encodings_path.open("rb") as file:
        data = pickle.load(file)

    return data["names"], data["encodings"]


def recognize_face(face_encoding, known_names: list[str], known_encodings: list, tolerance: float) -> str:
    if not known_encodings:
        return "Unknown"

    face_distances = face_recognition.face_distance(known_encodings, face_encoding)
    best_match_index = int(np.argmin(face_distances))

    if face_distances[best_match_index] <= tolerance:
        return known_names[best_match_index]

    return "Unknown"


def draw_face_label(frame, location: tuple[int, int, int, int], name: str) -> None:
    top, right, bottom, left = location
    color = (0, 180, 0) if name != "Unknown" else (0, 0, 255)

    cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
    cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
    cv2.putText(
        frame,
        name,
        (left + 6, bottom - 10),
        cv2.FONT_HERSHEY_DUPLEX,
        0.75,
        (255, 255, 255),
        1,
    )


def scale_face_location(
    location: tuple[int, int, int, int], scale: float
) -> tuple[int, int, int, int]:
    top, right, bottom, left = location
    return (
        int(top / scale),
        int(right / scale),
        int(bottom / scale),
        int(left / scale),
    )


def run_attendance(
    encodings_path: Path,
    camera_index: int,
    tolerance: float,
    frame_scale: float,
) -> None:
    known_names, known_encodings = load_known_faces(encodings_path)
    logger = AttendanceLogger()

    video_capture = cv2.VideoCapture(camera_index)
    if not video_capture.isOpened():
        raise RuntimeError(f"Could not open webcam at index {camera_index}")

    print("Smart Attendance System started. Press 'q' to quit.")

    try:
        while True:
            success, frame = video_capture.read()
            if not success:
                print("Could not read frame from webcam.")
                break

            small_frame = cv2.resize(frame, (0, 0), fx=frame_scale, fy=frame_scale)
            rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

            face_locations = face_recognition.face_locations(rgb_small_frame, model="hog")
            face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

            for face_location, face_encoding in zip(face_locations, face_encodings):
                name = recognize_face(face_encoding, known_names, known_encodings, tolerance)
                original_location = scale_face_location(face_location, frame_scale)
                draw_face_label(frame, original_location, name)

                if logger.mark_attendance(name):
                    print(f"Marked attendance: {name}")

            cv2.imshow(WINDOW_NAME, frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        video_capture.release()
        cv2.destroyAllWindows()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run webcam-based smart attendance.")
    parser.add_argument(
        "--encodings",
        type=Path,
        default=Path("encodings") / "known_faces.pkl",
        help="Path to encoded known face data.",
    )
    parser.add_argument(
        "--camera",
        type=int,
        default=0,
        help="Webcam index. Use 1 if your external webcam is not camera 0.",
    )
    parser.add_argument(
        "--tolerance",
        type=float,
        default=0.5,
        help="Lower is stricter. Common values: 0.45 to 0.6.",
    )
    parser.add_argument(
        "--frame-scale",
        type=float,
        default=0.25,
        help="Resize factor for faster processing. 0.25 means 25 percent size.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    run_attendance(
        encodings_path=args.encodings,
        camera_index=args.camera,
        tolerance=args.tolerance,
        frame_scale=args.frame_scale,
    )


if __name__ == "__main__":
    main()
