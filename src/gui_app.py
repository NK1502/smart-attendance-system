from __future__ import annotations

import subprocess
import sys
from datetime import datetime
from pathlib import Path
from tkinter import END, LEFT, RIGHT, Button, Entry, Frame, Label, StringVar, Text, Tk, messagebox


PROJECT_ROOT = Path(__file__).resolve().parent.parent
PYTHON_EXE = sys.executable


class SmartAttendanceApp:
    def __init__(self) -> None:
        self.root = Tk()
        self.root.title("Smart Attendance System")
        self.root.geometry("760x560")
        self.root.configure(bg="#f4f7fb")
        self.root.minsize(720, 520)

        self.camera_index = StringVar(value="1")
        self.tolerance = StringVar(value="0.5")
        self.student_name = StringVar()
        self.attendance_process: subprocess.Popen | None = None

        self.build_layout()
        self.refresh_status()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def build_layout(self) -> None:
        header = Frame(self.root, bg="#1f4e79", padx=24, pady=22)
        header.pack(fill="x")

        Label(
            header,
            text="Smart Attendance System",
            font=("Segoe UI", 22, "bold"),
            bg="#1f4e79",
            fg="white",
        ).pack(anchor="w")
        Label(
            header,
            text="Face recognition attendance with webcam or phone camera",
            font=("Segoe UI", 11),
            bg="#1f4e79",
            fg="#dbeafe",
        ).pack(anchor="w", pady=(4, 0))

        content = Frame(self.root, bg="#f4f7fb", padx=24, pady=22)
        content.pack(fill="both", expand=True)

        controls = Frame(content, bg="#f4f7fb")
        controls.pack(fill="x")

        self.add_input(controls, "Camera Index", self.camera_index)
        self.add_input(controls, "Tolerance", self.tolerance)
        self.add_input(controls, "Student Name", self.student_name, width=22)

        buttons = Frame(content, bg="#f4f7fb", pady=18)
        buttons.pack(fill="x")

        Button(
            buttons,
            text="Encode Known Faces",
            command=self.encode_faces,
            bg="#2563eb",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=8,
        ).pack(side=LEFT, padx=(0, 10))

        Button(
            buttons,
            text="Register New Face",
            command=self.register_new_face,
            bg="#7c3aed",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=8,
        ).pack(side=LEFT, padx=(0, 10))

        Button(
            buttons,
            text="Start Attendance",
            command=self.start_attendance,
            bg="#15803d",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=8,
        ).pack(side=LEFT, padx=(0, 10))

        Button(
            buttons,
            text="Stop Attendance",
            command=self.stop_attendance,
            bg="#b91c1c",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=8,
        ).pack(side=LEFT, padx=(0, 10))

        Button(
            buttons,
            text="Open Logs",
            command=self.open_logs,
            bg="#475569",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=8,
        ).pack(side=RIGHT)

        self.status_label = Label(
            content,
            text="",
            font=("Segoe UI", 10),
            bg="#f4f7fb",
            fg="#334155",
            anchor="w",
            justify=LEFT,
        )
        self.status_label.pack(fill="x", pady=(4, 10))

        Label(
            content,
            text="Activity",
            font=("Segoe UI", 12, "bold"),
            bg="#f4f7fb",
            fg="#0f172a",
        ).pack(anchor="w")

        self.output_box = Text(
            content,
            height=13,
            bg="white",
            fg="#0f172a",
            font=("Consolas", 10),
            wrap="word",
            relief="solid",
            borderwidth=1,
        )
        self.output_box.pack(fill="both", expand=True, pady=(8, 0))

    def add_input(self, parent: Frame, label_text: str, variable: StringVar, width: int = 14) -> None:
        wrapper = Frame(parent, bg="#f4f7fb")
        wrapper.pack(side=LEFT, padx=(0, 18))

        Label(
            wrapper,
            text=label_text,
            font=("Segoe UI", 10, "bold"),
            bg="#f4f7fb",
            fg="#334155",
        ).pack(anchor="w")
        Entry(wrapper, textvariable=variable, width=width, font=("Segoe UI", 11)).pack(anchor="w", pady=(4, 0))

    def register_new_face(self) -> None:
        student_name = self.student_name.get().strip()
        if not student_name:
            messagebox.showerror("Student name required", "Enter a student name before registering.")
            return

        command = [
            PYTHON_EXE,
            "src/register_face.py",
            "--name",
            student_name,
            "--camera",
            self.camera_index.get().strip() or "0",
            "--max-images",
            "5",
        ]
        self.append_output(f"Registering new face for {student_name}. Press s to save photos, q to quit.")
        subprocess.Popen(command, cwd=PROJECT_ROOT)

    def encode_faces(self) -> None:
        self.append_output("Encoding known faces...")
        result = subprocess.run(
            [PYTHON_EXE, "src/encode_faces.py"],
            cwd=PROJECT_ROOT,
            text=True,
            capture_output=True,
        )
        self.append_output(result.stdout)
        if result.stderr:
            self.append_output(result.stderr)
        self.refresh_status()

    def start_attendance(self) -> None:
        if self.attendance_process and self.attendance_process.poll() is None:
            messagebox.showinfo("Already running", "Attendance is already running.")
            return

        command = [
            PYTHON_EXE,
            "src/main.py",
            "--camera",
            self.camera_index.get().strip() or "0",
            "--tolerance",
            self.tolerance.get().strip() or "0.5",
        ]
        self.attendance_process = subprocess.Popen(command, cwd=PROJECT_ROOT)
        self.append_output("Attendance started. Use the OpenCV window and press q to quit.")
        self.refresh_status()

    def stop_attendance(self) -> None:
        if not self.attendance_process or self.attendance_process.poll() is not None:
            self.append_output("Attendance is not currently running.")
            return

        self.attendance_process.terminate()
        self.attendance_process = None
        self.append_output("Attendance stopped.")
        self.refresh_status()

    def open_logs(self) -> None:
        logs_dir = PROJECT_ROOT / "attendance_logs"
        logs_dir.mkdir(exist_ok=True)
        subprocess.Popen(["explorer", str(logs_dir)])

    def refresh_status(self) -> None:
        encodings_path = PROJECT_ROOT / "encodings" / "known_faces.pkl"
        today = datetime.now().strftime("%Y-%m-%d")
        log_path = PROJECT_ROOT / "attendance_logs" / f"attendance_{today}.csv"

        encoding_status = "Ready" if encodings_path.exists() else "Missing encodings"
        log_status = "Created" if log_path.exists() else "No log yet today"
        run_status = (
            "Running"
            if self.attendance_process and self.attendance_process.poll() is None
            else "Stopped"
        )

        self.status_label.config(
            text=(
                f"Encodings: {encoding_status}    "
                f"Today's log: {log_status}    "
                f"Attendance: {run_status}"
            )
        )

    def append_output(self, text: str) -> None:
        if not text:
            return
        self.output_box.insert(END, text.rstrip() + "\n")
        self.output_box.see(END)

    def on_close(self) -> None:
        self.stop_attendance()
        self.root.destroy()

    def run(self) -> None:
        self.root.mainloop()


if __name__ == "__main__":
    SmartAttendanceApp().run()
