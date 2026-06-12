# PCC Student Grade Management System — Python CLI Client

A secure, object-oriented Python console application (CLI) designed for Pasadena City College (PCC) students, teachers, and administrators. This client communicates with a secure Java Spring Boot REST API running locally at `http://localhost:8081`.

The application features a modern, premium terminal interface styled using the `rich` library, implementing curated colors, beautiful tables, panels, and input overlays.

---

## 🌟 Key Features

*   **Role-Based Access Control (RBAC)**: Enforces strict navigation, forms, and actions tailored to the logged-in user:
    *   **Admin**: Full read/write capability. Can view/modify all student fields (including sensitive address and phone fields), delete students, manage backend user accounts directory, modify grade records, and export resources.
    *   **Teacher**: View student list, update details (automatically locking secure phone and address fields to avoid API constraint violations), and update scores and descriptive feedback. Cannot access the user accounts directory or delete students.
    *   **Student**: Access to a personalized dashboard viewing only their own profile details and scorecard (grades/feedback).
*   **Access Security (JWT)**: Authenticates credentials to receive a JSON Web Token (JWT) Bearer token. Attaches `Authorization: Bearer <JWT_TOKEN>` header automatically to authenticate all subsequent REST resource requests.
*   **Remember Me Session Caching**: Toggleable option during login to save session credentials in a hidden local config file (`~/.pcc_session.json`). On subsequent runs, the client automatically attempts a silent login, verifying token validity before bypassing the login screen.
*   **Forgot Password Mock Flow**: Displays a clean mock warning redirecting the user to contact the PCC Administrator or Help Desk.
*   **Local Grade Score Validation**: Restricts grade updates locally, ensuring new scores are non-negative and do not exceed the assignment's maximum point limit.
*   **CSV/JSON Exporters**: Offers local data export capabilities. Flattens nested models (e.g. Student, Assignment, Course) for structured, readable CSV column tables.

---

## 🔑 Default Accounts & Access

On startup, the backend seeds the following initial accounts:

| Username | Password | Role | Access Level |
| :--- | :--- | :--- | :--- |
| `admin` | `admin123` | **ADMIN** | Full dashboard control: manage users, modify student profiles, edit/delete records. |
| `teacher` | `teacher123` | **TEACHER** | View students, manage grades/feedback. Sensitive student fields (Address/Phone) are read-only. |
| `student@pasadena.edu` | `student123` | **STUDENT** | View own profile details and personal grade scorecard only. |

---

## 📂 Project Structure

```text
student-grade-management-cli/
├── requirements.txt         # Package dependencies (requests, rich)
├── main.py                  # Entrypoint script; instantiates and starts CLI loop
├── session_manager.py       # Handles local session caching and file writes
├── api_client.py            # Handles REST API communication and JWT authorization headers
├── data_exporter.py         # Exports data to pretty-printed JSON or tabular CSV formats
├── cli_panel.py             # Coordinates role dashboards, tables, validation checks, and views
└── test_integration.py      # Integration testing script to run automated REST assertions
```

---

## 🚀 Setup & Launch Guide

### Prerequisites
*   **Python 3.8** or higher
*   **Java JDK 17** or higher (required to run the local Spring Boot backend service)

### Step 1: Start the Backend Server
Make sure the Spring Boot application (located in the sibling folder `student-grade-management-system`) is running:
```bash
# From the backend directory
./mvnw spring-boot:run
```
The server will boot on **`http://localhost:8081`**.

### Step 2: Set Up Python Virtual Environment
Navigate to this client directory and create a virtual environment:
```bash
# Create venv
python -m venv venv

# Activate venv (Windows)
.\venv\Scripts\activate

.\venv\Scripts\python main.py

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Run the CLI Portal
With the backend server active and the virtual environment enabled:
```bash
python main.py
```

---

## 🧪 Running Integration Tests

An automated validation script is provided to verify connection integrity, CRUD operations, and role-based restrictions (Teacher 403 / Student 403 blocks) against the live API:

```bash
.\venv\Scripts\python test_integration.py
```