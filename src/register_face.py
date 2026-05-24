from __future__ import annotations

import argparse
import re
from datetime import datetime
from pathlib import Path

import cv2


WINDOW_NAME = "Register New Face"


def safe_folder_name(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", name.strip())
    return cleaned.strip("_")


def register_face(student_name: str, camera_index: int, output_dir: Path, max_images: int) -> None:
    folder_name = safe_folder_name(student_name)
    if not folder_name:
        raise ValueError("Student name cannot be empty.")

    student_dir = output_dir / folder_name
    student_dir.mkdir(parents=True, exist_ok=True)

    capture = cv2.VideoCapture(camera_index)
    if not capture.isOpened():
        raise RuntimeError(f"Could not open webcam at index {camera_index}")

    saved_count = 0
    print("Registration started.")
    print("Press 's' to save a photo. Press 'q' to quit.")

    try:
        while True:
            success, frame = capture.read()
            if not success:
                print("Could not read frame from webcam.")
                break

            display_frame = frame.copy()
            cv2.putText(
                display_frame,
                f"{folder_name}: press s to save, q to quit ({saved_count}/{max_images})",
                (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (0, 255, 0),
                2,
            )
            cv2.imshow(WINDOW_NAME, display_frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("s"):
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                image_path = student_dir / f"{folder_name}_{timestamp}.jpg"
                cv2.imwrite(str(image_path), frame)
                saved_count += 1
                print(f"Saved {image_path}")

                if saved_count >= max_images:
                    print("Finished capturing requested images.")
                    break
            elif key == ord("q"):
                break
    finally:
        capture.release()
        cv2.destroyAllWindows()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Register a new student's face images.")
    parser.add_argument("--name", required=True, help="Student name.")
    parser.add_argument("--camera", type=int, default=0, help="Webcam index.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("known_faces"),
        help="Known faces directory.",
    )
    parser.add_argument("--max-images", type=int, default=5, help="Number of photos to capture.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    register_face(
        student_name=args.name,
        camera_index=args.camera,
        output_dir=args.output_dir,
        max_images=args.max_images,
    )


if __name__ == "__main__":
    main()
