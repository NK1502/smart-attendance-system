from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path


class AttendanceLogger:
    def __init__(self, logs_dir: Path | str = "attendance_logs") -> None:
        self.logs_dir = Path(logs_dir)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.marked_names: set[str] = set()

    def today_log_path(self) -> Path:
        today = datetime.now().strftime("%Y-%m-%d")
        return self.logs_dir / f"attendance_{today}.csv"

    def mark_attendance(self, name: str) -> bool:
        clean_name = name.strip()
        if not clean_name or clean_name.lower() == "unknown":
            return False

        if clean_name in self.marked_names:
            return False

        log_path = self.today_log_path()
        file_exists = log_path.exists()
        now = datetime.now()

        with log_path.open("a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            if not file_exists:
                writer.writerow(["name", "date", "time"])

            writer.writerow(
                [
                    clean_name,
                    now.strftime("%Y-%m-%d"),
                    now.strftime("%H:%M:%S"),
                ]
            )

        self.marked_names.add(clean_name)
        return True


if __name__ == "__main__":
    logger = AttendanceLogger()
    was_marked = logger.mark_attendance("Demo Student")
    print("Marked attendance" if was_marked else "Already marked")
