"""Student Record Manager — a small OOP-based Tkinter application.

Run with: python student_manager.py
Records are saved in students.json beside this file.
"""
from __future__ import annotations

import json
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk
from typing import Any


class Student:
    """One student record, with validation kept inside the model."""

    def __init__(self, name: str, roll_no: str, department: str, percentage: float):
        self.name = name
        self.roll_no = roll_no
        self.department = department
        self.percentage = percentage

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        value = value.strip()
        if not value:
            raise ValueError("Name is required.")
        self._name = value

    @property
    def roll_no(self) -> str:
        return self._roll_no

    @roll_no.setter
    def roll_no(self, value: str) -> None:
        value = value.strip()
        if not value:
            raise ValueError("Roll number is required.")
        self._roll_no = value

    @property
    def department(self) -> str:
        return self._department

    @department.setter
    def department(self, value: str) -> None:
        value = value.strip()
        if not value:
            raise ValueError("Department is required.")
        self._department = value

    @property
    def percentage(self) -> float:
        return self._percentage

    @percentage.setter
    def percentage(self, value: float) -> None:
        try:
            number = float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError("Percentage must be a number from 0 to 100.") from exc
        if not 0 <= number <= 100:
            raise ValueError("Percentage must be between 0 and 100.")
        self._percentage = number

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "roll_no": self.roll_no,
            "department": self.department,
            "percentage": self.percentage,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Student":
        return cls(
            data["name"], data["roll_no"], data["department"], data["percentage"]
        )


class StudentManager:
    """Owns student records and hides the details of JSON storage."""

    def __init__(self, storage_file: Path):
        self._storage_file = storage_file
        self._students = self._load()

    def _load(self) -> list[Student]:
        if not self._storage_file.exists():
            return []
        try:
            raw_records = json.loads(self._storage_file.read_text(encoding="utf-8"))
            if not isinstance(raw_records, list):
                raise ValueError("The data file must contain a list of student records.")
            students = [Student.from_dict(record) for record in raw_records]
            rolls = [student.roll_no.casefold() for student in students]
            if len(rolls) != len(set(rolls)):
                raise ValueError("The data file contains duplicate roll numbers.")
            return students
        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"Could not read {self._storage_file.name}: {exc}") from exc

    def _save(self) -> None:
        content = [student.to_dict() for student in self._students]
        self._storage_file.write_text(
            json.dumps(content, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    @property
    def students(self) -> tuple[Student, ...]:
        return tuple(self._students)

    def _ensure_unique_roll(self, roll_no: str, except_roll: str | None = None) -> None:
        target = roll_no.casefold()
        for student in self._students:
            if student.roll_no.casefold() == target and student.roll_no != except_roll:
                raise ValueError(f"Roll number '{roll_no}' already exists.")

    def add(self, student: Student) -> None:
        self._ensure_unique_roll(student.roll_no)
        self._students.append(student)
        self._save()

    def update(self, old_roll_no: str, updated_student: Student) -> None:
        self._ensure_unique_roll(updated_student.roll_no, except_roll=old_roll_no)
        for index, student in enumerate(self._students):
            if student.roll_no == old_roll_no:
                self._students[index] = updated_student
                self._save()
                return
        raise ValueError("That student record could not be found.")

    def delete(self, roll_no: str) -> None:
        for index, student in enumerate(self._students):
            if student.roll_no == roll_no:
                del self._students[index]
                self._save()
                return
        raise ValueError("That student record could not be found.")


class StudentApp(tk.Tk):
    """Tkinter user interface; it delegates record work to StudentManager."""

    def __init__(self, manager: StudentManager):
        super().__init__()
        self.manager = manager
        self._selected_roll: str | None = None
        self.title("Student Record Manager")
        self.geometry("850x570")
        self.minsize(700, 500)
        self.configure(bg="#f4f7fb")
        self._configure_style()
        self._build_ui()
        self._refresh_table()

    def _configure_style(self) -> None:
        style = ttk.Style(self)
        if "vista" in style.theme_names():
            style.theme_use("vista")
        style.configure("Treeview", rowheight=29, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.configure("TButton", font=("Segoe UI", 10), padding=(10, 7))
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), padding=(12, 8))
        style.configure("TLabel", background="#f4f7fb", font=("Segoe UI", 10))

    def _build_ui(self) -> None:
        outer = ttk.Frame(self, padding=22)
        outer.pack(fill="both", expand=True)

        ttk.Label(outer, text="Student Record Manager", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        ttk.Label(outer, text="Add, edit, and keep student details saved on this computer.").pack(anchor="w", pady=(2, 16))

        form = ttk.LabelFrame(outer, text="Student details", padding=14)
        form.pack(fill="x", pady=(0, 14))

        self.name_var = tk.StringVar()
        self.roll_var = tk.StringVar()
        self.department_var = tk.StringVar()
        self.percentage_var = tk.StringVar()

        fields = [
            ("Name", self.name_var),
            ("Roll no.", self.roll_var),
            ("Department", self.department_var),
            ("Percentage", self.percentage_var),
        ]
        for column, (label, variable) in enumerate(fields):
            cell = ttk.Frame(form)
            cell.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 10, 0))
            ttk.Label(cell, text=label).pack(anchor="w", pady=(0, 5))
            ttk.Entry(cell, textvariable=variable).pack(fill="x")
            form.columnconfigure(column, weight=1)

        actions = ttk.Frame(form)
        actions.grid(row=1, column=0, columnspan=4, sticky="w", pady=(14, 0))
        ttk.Button(actions, text="Add student", style="Accent.TButton", command=self._add).pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="Update selected", command=self._update).pack(side="left", padx=4)
        ttk.Button(actions, text="Delete selected", command=self._delete).pack(side="left", padx=4)
        ttk.Button(actions, text="Clear form", command=self._clear_form).pack(side="left", padx=4)

        list_frame = ttk.LabelFrame(outer, text="Student records", padding=10)
        list_frame.pack(fill="both", expand=True)
        columns = ("name", "roll_no", "department", "percentage")
        self.table = ttk.Treeview(list_frame, columns=columns, show="headings", selectmode="browse")
        headings = {
            "name": ("Name", 210),
            "roll_no": ("Roll no.", 130),
            "department": ("Department", 200),
            "percentage": ("Percentage", 130),
        }
        for column, (heading, width) in headings.items():
            self.table.heading(column, text=heading)
            self.table.column(column, width=width, minwidth=80, anchor="w")
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.table.bind("<<TreeviewSelect>>", self._on_select)

        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(outer, textvariable=self.status_var).pack(anchor="w", pady=(8, 0))

    def _student_from_form(self) -> Student:
        return Student(
            self.name_var.get(),
            self.roll_var.get(),
            self.department_var.get(),
            self.percentage_var.get(),
        )

    def _add(self) -> None:
        try:
            self.manager.add(self._student_from_form())
        except (ValueError, OSError) as exc:
            messagebox.showerror("Could not add student", str(exc), parent=self)
            return
        self._refresh_table()
        self._clear_form()
        self.status_var.set("Student added and saved.")

    def _update(self) -> None:
        if self._selected_roll is None:
            messagebox.showinfo("Select a student", "Choose a student record from the table first.", parent=self)
            return
        try:
            self.manager.update(self._selected_roll, self._student_from_form())
        except (ValueError, OSError) as exc:
            messagebox.showerror("Could not update student", str(exc), parent=self)
            return
        self._refresh_table()
        self._clear_form()
        self.status_var.set("Student updated and saved.")

    def _delete(self) -> None:
        if self._selected_roll is None:
            messagebox.showinfo("Select a student", "Choose a student record from the table first.", parent=self)
            return
        if not messagebox.askyesno("Delete student", "Delete the selected student record?", parent=self):
            return
        try:
            self.manager.delete(self._selected_roll)
        except (ValueError, OSError) as exc:
            messagebox.showerror("Could not delete student", str(exc), parent=self)
            return
        self._refresh_table()
        self._clear_form()
        self.status_var.set("Student deleted.")

    def _on_select(self, _event: object) -> None:
        selection = self.table.selection()
        if not selection:
            return
        values = self.table.item(selection[0], "values")
        self._selected_roll = str(values[1])
        self.name_var.set(values[0])
        self.roll_var.set(values[1])
        self.department_var.set(values[2])
        self.percentage_var.set(str(values[3]).replace("%", ""))
        self.status_var.set(f"Selected roll no. {self._selected_roll}")

    def _refresh_table(self) -> None:
        for item in self.table.get_children():
            self.table.delete(item)
        for student in self.manager.students:
            self.table.insert(
                "", "end",
                values=(student.name, student.roll_no, student.department, f"{student.percentage:g}%"),
            )

    def _clear_form(self) -> None:
        self._selected_roll = None
        self.name_var.set("")
        self.roll_var.set("")
        self.department_var.set("")
        self.percentage_var.set("")
        for item in self.table.selection():
            self.table.selection_remove(item)
        self.status_var.set("Ready")


def main() -> None:
    data_file = Path(__file__).with_name("students.json")
    try:
        manager = StudentManager(data_file)
    except ValueError as exc:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Student data could not be loaded", str(exc), parent=root)
        root.destroy()
        return
    StudentApp(manager).mainloop()


if __name__ == "__main__":
    main()
