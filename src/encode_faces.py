from __future__ import annotations

import argparse
import pickle
from pathlib import Path

import face_recognition
import numpy as np
from PIL import Image, ImageOps


SUPPORTED_IMAGE_TYPES = {".jpg", ".jpeg", ".png"}


def find_student_images(known_faces_dir: Path) -> list[tuple[str, Path]]:
    image_paths: list[tuple[str, Path]] = []

    for student_dir in sorted(known_faces_dir.iterdir()):
        if not student_dir.is_dir():
            continue

        student_name = student_dir.name
        for image_path in sorted(student_dir.iterdir()):
            if image_path.suffix.lower() in SUPPORTED_IMAGE_TYPES:
                image_paths.append((student_name, image_path))

    return image_paths


def largest_face(face_locations: list[tuple[int, int, int, int]]) -> tuple[int, int, int, int]:
    return max(
        face_locations,
        key=lambda location: (location[2] - location[0]) * (location[1] - location[3]),
    )


def encode_known_faces(known_faces_dir: Path) -> dict[str, list]:
    names: list[str] = []
    encodings: list = []

    image_paths = find_student_images(known_faces_dir)
    if not image_paths:
        raise ValueError(f"No supported images found in {known_faces_dir}")

    for student_name, image_path in image_paths:
        with Image.open(image_path) as pil_image:
            image = np.array(ImageOps.exif_transpose(pil_image).convert("RGB"))

        face_locations = face_recognition.face_locations(
            image,
            number_of_times_to_upsample=2,
            model="hog",
        )

        if not face_locations:
            print(f"[SKIP] No face detected: {image_path}")
            continue

        selected_face = largest_face(face_locations)
        face_encodings = face_recognition.face_encodings(image, [selected_face])

        if not face_encodings:
            print(f"[SKIP] Could not encode face: {image_path}")
            continue

        names.append(student_name)
        encodings.append(face_encodings[0])
        print(f"[OK] Encoded {student_name}: {image_path.name}")

    if not encodings:
        raise ValueError("No face encodings were created. Check image quality and folder structure.")

    return {"names": names, "encodings": encodings}


def save_encodings(data: dict[str, list], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("wb") as file:
        pickle.dump(data, file)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Encode known student faces for attendance.")
    parser.add_argument(
        "--known-faces",
        type=Path,
        default=Path("known_faces"),
        help="Folder containing one subfolder per student.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("encodings") / "known_faces.pkl",
        help="Path where encoded face data will be saved.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    data = encode_known_faces(args.known_faces)
    save_encodings(data, args.output)
    print(f"Saved {len(data['encodings'])} encodings to {args.output}")


if __name__ == "__main__":
    main()
