import csv
import json
import os
from typing import List, Dict, Any

class DataExporter:
    """
    Exports data (Students or Grades) to JSON or CSV formats.
    Handles flattening of nested JSON objects for neat CSV rendering.
    """
    @staticmethod
    def export_to_json(data: List[Dict[str, Any]], filepath: str) -> bool:
        """
        Exports list of dictionaries to a JSON file.
        """
        try:
            # Ensure folder directory exists
            directory = os.path.dirname(filepath)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)

            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4)
            return True
        except Exception:
            return False

    @staticmethod
    def export_to_csv(data: List[Dict[str, Any]], filepath: str, data_type: str) -> bool:
        """
        Flattens data list and exports to a CSV file.
        data_type: 'students' or 'grades'
        """
        if not data:
            return False

        try:
            # Ensure folder directory exists
            directory = os.path.dirname(filepath)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)

            if data_type.lower() == "students":
                headers = ["ID", "First Name", "Last Name", "Email", "Phone Number", "Address"]
                rows = []
                for item in data:
                    rows.append([
                        item.get("id"),
                        item.get("firstName"),
                        item.get("lastName"),
                        item.get("email"),
                        item.get("phoneNumber"),
                        item.get("address")
                    ])

            elif data_type.lower() == "grades":
                headers = [
                    "Grade ID", "Student ID", "Student First Name", "Student Last Name", "Student Email",
                    "Assignment ID", "Assignment Title", "Max Points", "Course Code", "Course Name",
                    "Score", "Feedback"
                ]
                rows = []
                for item in data:
                    student = item.get("student") or {}
                    assignment = item.get("assignment") or {}
                    course = assignment.get("course") or {}
                    rows.append([
                        item.get("id"),
                        student.get("id"),
                        student.get("firstName"),
                        student.get("lastName"),
                        student.get("email"),
                        assignment.get("id"),
                        assignment.get("title"),
                        assignment.get("maxPoints"),
                        course.get("courseCode"),
                        course.get("courseName"),
                        item.get("score"),
                        item.get("feedback")
                    ])
            else:
                # Fallback to key-value if not standard
                headers = list(data[0].keys())
                rows = [[item.get(h) for h in headers] for item in data]

            with open(filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(headers)
                writer.writerows(rows)
            return True
        except Exception:
            return False
