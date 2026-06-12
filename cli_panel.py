import sys
import os
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.text import Text
from rich.align import Align

from api_client import APIClient, APIError, APIConnectionError
from session_manager import SessionManager
from data_exporter import DataExporter

class CLIPanel:
    """
    Main console UI panel. Coordinates login, menus, forms, and outputs.
    Uses the 'rich' library for modern terminal styling.
    """
    def __init__(self, api_client: APIClient, session_manager: SessionManager):
        self.api = api_client
        self.session = session_manager
        self.console = Console()

    def run(self):
        """
        Starts the application loop.
        """
        # Try auto-login on startup
        self.auto_login()

        while True:
            if not self.session.token:
                self.show_login_screen()
            else:
                role = self.session.role
                if role == "ADMIN":
                    self.show_admin_dashboard()
                elif role == "TEACHER":
                    self.show_teacher_dashboard()
                elif role == "STUDENT":
                    self.show_student_dashboard()
                else:
                    self.console.print("[red]Unknown role detected. Logging out...[/red]")
                    self.session.clear_session()

    def auto_login(self):
        """
        Attempts to login using cached session token.
        """
        token, username, role = self.session.load_session()
        if token:
            self.console.print(Panel(
                f"[cyan]Found cached session for [bold]{username}[/bold] ({role}). Verifying session...[/cyan]",
                title="Remember Me Auto-Login",
                border_style="blue"
            ))
            self.api.token = token
            try:
                # Test connection and token validity
                self.api.get_students()
                self.console.print(f"[green]✔ Auto-login successful! Welcome back, {username}.[/green]")
            except (APIError, APIConnectionError) as e:
                self.console.print("[yellow]Session expired or server unreachable. Please log in again.[/yellow]")
                self.session.clear_session()
                self.api.token = None

    def show_login_screen(self):
        """
        Renders the login portal with options.
        """
        self.console.clear()
        
        banner = Text()
        banner.append("PCC Student Grade Management System\n", style="bold cyan")
        banner.append("Pasadena City College Portal — Secure CLI Client", style="italic white")
        
        self.console.print(Align.center(Panel(banner, border_style="cyan", padding=(1, 5))))
        self.console.print("\n[bold]Authentication Menu:[/bold]")
        self.console.print("1. Log In")
        self.console.print("2. Forgot Password")
        self.console.print("3. Exit Application")
        
        choice = Prompt.ask("\nSelect option", choices=["1", "2", "3"])
        
        if choice == "1":
            self.perform_login()
        elif choice == "2":
            self.show_forgot_password()
        elif choice == "3":
            self.console.print("[cyan]Thank you for using the PCC Student Grade Management System. Goodbye![/cyan]")
            sys.exit(0)

    def perform_login(self):
        """
        Handles username/password input and JWT authentication.
        """
        self.console.print("\n[bold]Please enter credentials:[/bold]")
        username = Prompt.ask("Username (or Student Email)")
        password = Prompt.ask("Password", password=True)
        remember_me = Confirm.ask("Enable 'Remember Me' for automatic login next time?", default=False)
        
        res = None
        error_msg = None
        conn_error = None
        
        with self.console.status("[bold green]Authenticating...[/bold green]"):
            try:
                res = self.api.login(username, password)
            except APIError as e:
                error_msg = e.message
            except APIConnectionError as e:
                conn_error = str(e)
        
        if res:
            token = res.get("token")
            role = res.get("role")
            user = res.get("username")
            
            if remember_me:
                self.session.save_session(token, user, role)
            else:
                self.session.token = token
                self.session.username = user
                self.session.role = role
            
            self.console.print(f"\n[bold green]✔ Success! Logged in as {user} ({role}).[/bold green]\n")
            Prompt.ask("Press Enter to continue to dashboard")
        elif error_msg:
            self.console.print(f"\n[red]❌ Login Failed: {error_msg}[/red]\n")
            Prompt.ask("Press Enter to continue")
        elif conn_error:
            self.console.print(f"\n[red]❌ Server Connection Error: {conn_error}[/red]\n")
            Prompt.ask("Press Enter to continue")

    def show_forgot_password(self):
        """
        Displays central password recovery instructions.
        """
        msg = Text()
        msg.append("🔒 Central Password Recovery Notice\n\n", style="bold yellow")
        msg.append("PCC account credentials and password recovery are managed centrally by the ")
        msg.append("Pasadena City College IT Administration.\n\n", style="cyan")
        msg.append("To reset or retrieve your password:\n", style="bold white")
        msg.append("1. Contact the PCC Help Desk at ", style="white")
        msg.append("helpdesk@pasadena.edu\n", style="bold green")
        msg.append("2. Call the PCC IT Services Office at ", style="white")
        msg.append("(626) 555-0100\n", style="bold green")
        msg.append("3. Visit the IT Support Center in Room C-201.", style="white")
        
        self.console.print(Panel(msg, title="Forgot Password Recovery", border_style="yellow", padding=(1, 2)))
        Prompt.ask("\nPress Enter to return to authentication menu")

    def handle_logout(self):
        """
        Logs out, optionally deleting remember-me session cache.
        """
        clear_cache = Confirm.ask("Do you want to clear your saved credentials (disable Auto-Login)?", default=True)
        if clear_cache:
            self.session.clear_session()
            self.console.print("[green]Saved credentials cleared.[/green]")
        else:
            # Just clear memory token
            self.session.token = None
            self.session.username = None
            self.session.role = None
        
        self.api.token = None
        self.console.print("[green]Logged out successfully.[/green]")
        Prompt.ask("Press Enter to continue")

    # ==================== ADMIN DASHBOARD ====================
    def show_admin_dashboard(self):
        self.console.clear()
        self.console.print(Panel(
            f"[bold green]ADMIN DASHBOARD[/bold green] | Logged in as: [bold cyan]{self.session.username}[/bold cyan]",
            border_style="green"
        ))
        
        self.console.print("\n[bold]Main Operations Directory:[/bold]")
        self.console.print(" 1. View Student Directory")
        self.console.print(" 2. Search Student Profile by ID")
        self.console.print(" 3. Create New Student Record")
        self.console.print(" 4. Update Existing Student Profile")
        self.console.print(" 5. Delete Student Profile")
        self.console.print(" 6. View All Grades")
        self.console.print(" 7. View Grades for Specific Student")
        self.console.print(" 8. Modify Student Grade & Feedback")
        self.console.print(" 9. View User Accounts Directory")
        self.console.print("10. Register New User Account")
        self.console.print("11. Update User Account Details")
        self.console.print("12. Delete User Account")
        self.console.print("13. Import Grades from CSV")
        self.console.print("14. Export System Data (CSV/JSON)")
        self.console.print("15. Log Out")
        self.console.print("16. Exit Portal")
        
        choice = Prompt.ask("\nSelect action", choices=[str(i) for i in range(1, 17)])
        
        try:
            if choice == "1":
                self.admin_view_students()
            elif choice == "2":
                self.admin_search_student()
            elif choice == "3":
                self.admin_create_student()
            elif choice == "4":
                self.admin_update_student()
            elif choice == "5":
                self.admin_delete_student()
            elif choice == "6":
                self.admin_view_grades()
            elif choice == "7":
                self.admin_view_student_grades()
            elif choice == "8":
                self.admin_update_grade()
            elif choice == "9":
                self.admin_view_users()
            elif choice == "10":
                self.admin_register_user()
            elif choice == "11":
                self.admin_update_user()
            elif choice == "12":
                self.admin_delete_user()
            elif choice == "13":
                self.import_grades_from_csv()
            elif choice == "14":
                self.admin_export_data()
            elif choice == "15":
                self.handle_logout()
            elif choice == "16":
                self.console.print("[cyan]Exiting application. Goodbye![/cyan]")
                sys.exit(0)
        except (APIError, APIConnectionError) as e:
            self.console.print(f"\n[red]Error executing operation: {e}[/red]\n")
            Prompt.ask("Press Enter to continue")

    def admin_view_students(self):
        students = self.api.get_students()
        if not students:
            self.console.print("[yellow]No student profiles found in the database.[/yellow]")
            Prompt.ask("Press Enter to continue")
            return

        query = Prompt.ask("Filter by name or email (or press Enter to view all)").strip().lower()
        if query:
            filtered = [
                s for s in students 
                if query in s.get("firstName", "").lower() 
                or query in s.get("lastName", "").lower() 
                or query in s.get("email", "").lower()
            ]
        else:
            filtered = students

        if not filtered:
            self.console.print("[yellow]No students matched your search filter.[/yellow]")
            Prompt.ask("Press Enter to continue")
            return

        table = Table(title="PCC Student Directory", border_style="cyan")
        table.add_column("ID", style="bold magenta", justify="right")
        table.add_column("First Name", style="white")
        table.add_column("Last Name", style="white")
        table.add_column("Email", style="green")
        table.add_column("Phone Number", style="yellow")
        table.add_column("Address", style="blue")

        for s in filtered:
            table.add_row(
                str(s.get("id")),
                s.get("firstName", ""),
                s.get("lastName", ""),
                s.get("email", ""),
                s.get("phoneNumber", ""),
                s.get("address", "")
            )

        self.console.print(table)
        Prompt.ask("\nPress Enter to return to menu")

    def admin_search_student(self):
        student_id_str = Prompt.ask("Enter Student ID")
        if not student_id_str.isdigit():
            self.console.print("[red]Invalid ID format. Must be an integer.[/red]")
            Prompt.ask("Press Enter to continue")
            return

        student = self.api.get_student_by_id(int(student_id_str))
        self.console.print(Panel(
            f"[bold]ID:[/bold] {student.get('id')}\n"
            f"[bold]Name:[/bold] {student.get('firstName')} {student.get('lastName')}\n"
            f"[bold]Email:[/bold] {student.get('email')}\n"
            f"[bold]Phone Number:[/bold] {student.get('phoneNumber')}\n"
            f"[bold]Address:[/bold] {student.get('address')}",
            title="Student Profile Details",
            border_style="cyan"
        ))
        Prompt.ask("\nPress Enter to return to menu")

    def admin_create_student(self):
        self.console.print("\n[bold]Create New Student Profile:[/bold]")
        first_name = Prompt.ask("First Name").strip()
        last_name = Prompt.ask("Last Name").strip()
        email = Prompt.ask("Email Address").strip()
        phone_number = Prompt.ask("Phone Number (e.g. 626-555-0199)").strip()
        address = Prompt.ask("Home Address").strip()

        if not first_name or not last_name or not email:
            self.console.print("[red]First Name, Last Name, and Email are required fields.[/red]")
            Prompt.ask("Press Enter to continue")
            return

        res = self.api.create_student(first_name, last_name, email, phone_number, address)
        self.console.print(f"[green]✔ Student profile created successfully! New Student ID: {res.get('id')}[/green]")
        Prompt.ask("Press Enter to continue")

    def admin_update_student(self):
        student_id_str = Prompt.ask("Enter Student ID to update")
        if not student_id_str.isdigit():
            self.console.print("[red]Invalid ID format.[/red]")
            Prompt.ask("Press Enter to continue")
            return
        
        student_id = int(student_id_str)
        student = self.api.get_student_by_id(student_id)

        self.console.print(f"\n[bold]Updating profile for {student.get('firstName')} {student.get('lastName')} (ID: {student_id})[/bold]")
        self.console.print("[italic gray]Press Enter to keep current values.[/italic gray]\n")

        first_name = Prompt.ask("First Name", default=student.get("firstName"))
        last_name = Prompt.ask("Last Name", default=student.get("lastName"))
        email = Prompt.ask("Email Address", default=student.get("email"))
        phone_number = Prompt.ask("Phone Number", default=student.get("phoneNumber"))
        address = Prompt.ask("Home Address", default=student.get("address"))

        res = self.api.update_student(student_id, first_name, last_name, email, phone_number, address)
        self.console.print(f"[green]✔ Student profile (ID: {res.get('id')}) updated successfully![/green]")
        Prompt.ask("Press Enter to continue")

    def admin_delete_student(self):
        student_id_str = Prompt.ask("Enter Student ID to delete")
        if not student_id_str.isdigit():
            self.console.print("[red]Invalid ID format.[/red]")
            Prompt.ask("Press Enter to continue")
            return
        
        student_id = int(student_id_str)
        student = self.api.get_student_by_id(student_id)

        confirm = Confirm.ask(
            f"[red]⚠️ Are you sure you want to permanently delete student {student.get('firstName')} {student.get('lastName')} (ID: {student_id})? This cannot be undone![/red]",
            default=False
        )

        if confirm:
            self.api.delete_student(student_id)
            self.console.print("[green]✔ Student profile deleted successfully.[/green]")
        else:
            self.console.print("[cyan]Deletion cancelled.[/cyan]")
        Prompt.ask("Press Enter to continue")

    def admin_view_grades(self):
        grades = self.api.get_grades()
        if not grades:
            self.console.print("[yellow]No grades records found.[/yellow]")
            Prompt.ask("Press Enter to continue")
            return

        course_filter = Prompt.ask("Filter by Course Code (e.g. CS-101) or press Enter for all").strip().upper()
        if course_filter:
            filtered = [
                g for g in grades
                if g.get("assignment", {}).get("course", {}).get("courseCode", "").upper() == course_filter
            ]
        else:
            filtered = grades

        if not filtered:
            self.console.print("[yellow]No grade records matched that Course Code.[/yellow]")
            Prompt.ask("Press Enter to continue")
            return

        table = Table(title="Student Grade Records", border_style="cyan")
        table.add_column("Grade ID", style="bold magenta", justify="right")
        table.add_column("Student Name", style="white")
        table.add_column("Course Code", style="yellow")
        table.add_column("Assignment Title", style="cyan")
        table.add_column("Score", style="bold green", justify="right")
        table.add_column("Max Points", style="bold white", justify="right")
        table.add_column("Feedback", style="italic gray")

        for g in filtered:
            student = g.get("student") or {}
            assignment = g.get("assignment") or {}
            course = assignment.get("course") or {}
            
            table.add_row(
                str(g.get("id")),
                f"{student.get('firstName')} {student.get('lastName')}",
                course.get("courseCode", ""),
                assignment.get("title", ""),
                f"{g.get('score'):.1f}" if g.get("score") is not None else "N/A",
                f"{assignment.get('maxPoints'):.1f}" if assignment.get("maxPoints") is not None else "N/A",
                g.get("feedback", "")
            )

        self.console.print(table)
        Prompt.ask("\nPress Enter to return to menu")

    def admin_view_student_grades(self):
        student_id_str = Prompt.ask("Enter Student ID to view grades")
        if not student_id_str.isdigit():
            self.console.print("[red]Invalid ID format.[/red]")
            Prompt.ask("Press Enter to continue")
            return
        
        student_id = int(student_id_str)
        grades = self.api.get_grades_by_student_id(student_id)

        if not grades:
            self.console.print(f"[yellow]No grade records found for Student ID {student_id}.[/yellow]")
            Prompt.ask("Press Enter to continue")
            return

        student = grades[0].get("student") or {}
        table = Table(title=f"Grades Report for {student.get('firstName')} {student.get('lastName')} (ID: {student_id})", border_style="cyan")
        table.add_column("Grade ID", style="bold magenta", justify="right")
        table.add_column("Course Code", style="yellow")
        table.add_column("Assignment Title", style="cyan")
        table.add_column("Score", style="bold green", justify="right")
        table.add_column("Max Points", style="bold white", justify="right")
        table.add_column("Feedback", style="italic gray")

        for g in grades:
            assignment = g.get("assignment") or {}
            course = assignment.get("course") or {}
            table.add_row(
                str(g.get("id")),
                course.get("courseCode", ""),
                assignment.get("title", ""),
                f"{g.get('score'):.1f}" if g.get("score") is not None else "N/A",
                f"{assignment.get('maxPoints'):.1f}" if assignment.get("maxPoints") is not None else "N/A",
                g.get("feedback", "")
            )

        self.console.print(table)
        Prompt.ask("\nPress Enter to return to menu")

    def admin_update_grade(self):
        grade_id_str = Prompt.ask("Enter Grade Record ID to update")
        if not grade_id_str.isdigit():
            self.console.print("[red]Invalid ID format.[/red]")
            Prompt.ask("Press Enter to continue")
            return
        
        grade_id = int(grade_id_str)
        
        # We need the max points limit to validate locally first
        # Fetching all grades to find the target grade
        grades = self.api.get_grades()
        target_grade = next((g for g in grades if g.get("id") == grade_id), None)
        
        if not target_grade:
            self.console.print(f"[red]Grade Record ID {grade_id} not found.[/red]")
            Prompt.ask("Press Enter to continue")
            return

        assignment = target_grade.get("assignment") or {}
        student = target_grade.get("student") or {}
        course = assignment.get("course") or {}
        max_points = assignment.get("maxPoints", 100.0)

        self.console.print(Panel(
            f"[bold]Student:[/bold] {student.get('firstName')} {student.get('lastName')}\n"
            f"[bold]Course:[/bold] {course.get('courseCode')} - {course.get('courseName')}\n"
            f"[bold]Assignment:[/bold] {assignment.get('title')} (Max Points: {max_points})\n"
            f"[bold]Current Score:[/bold] {target_grade.get('score')} | [bold]Feedback:[/bold] {target_grade.get('feedback')}",
            title="Edit Grade Information",
            border_style="cyan"
        ))

        # Local validations loop for the score input
        while True:
            score_str = Prompt.ask("Enter New Score", default=str(target_grade.get("score")))
            try:
                score = float(score_str)
                if score < 0 or score > max_points:
                    self.console.print(f"[red]Validation Error: Score must be between 0.0 and {max_points} (Max Assignment Points).[/red]")
                    continue
                break
            except ValueError:
                self.console.print("[red]Validation Error: Please enter a valid decimal number.[/red]")

        feedback = Prompt.ask("Enter Descriptive Feedback", default=target_grade.get("feedback"))

        res = self.api.update_grade(grade_id, score, feedback)
        self.console.print("[green]✔ Grade updated successfully![/green]")
        Prompt.ask("Press Enter to continue")

    def admin_view_users(self):
        users = self.api.get_users()
        if not users:
            self.console.print("[yellow]No user accounts found.[/yellow]")
            Prompt.ask("Press Enter to continue")
            return

        table = Table(title="PCC User Accounts Directory", border_style="cyan")
        table.add_column("User ID", style="bold magenta", justify="right")
        table.add_column("Username/Email", style="white")
        table.add_column("Assigned Role", style="green")

        for u in users:
            table.add_row(
                str(u.get("id")),
                u.get("username", ""),
                u.get("role", "")
            )

        self.console.print(table)
        Prompt.ask("\nPress Enter to return to menu")

    def admin_register_user(self):
        self.console.print("\n[bold]Register New System User:[/bold]")
        username = Prompt.ask("Username / Email address").strip()
        password = Prompt.ask("Initial Password", password=True)
        role = Prompt.ask("Security Role", choices=["ADMIN", "TEACHER", "STUDENT"])

        if not username or not password:
            self.console.print("[red]Username and password are required.[/red]")
            Prompt.ask("Press Enter to continue")
            return

        res = self.api.register_user(username, password, role)
        self.console.print(f"[green]✔ User registered successfully: {res.get('message', 'Success')}[/green]")
        Prompt.ask("Press Enter to continue")

    def admin_update_user(self):
        user_id_str = Prompt.ask("Enter User ID to update")
        if not user_id_str.isdigit():
            self.console.print("[red]Invalid ID format.[/red]")
            Prompt.ask("Press Enter to continue")
            return
        
        user_id = int(user_id_str)
        user = self.api.get_user_by_id(user_id)

        self.console.print(f"\n[bold]Updating Account: {user.get('username')} (ID: {user_id})[/bold]")
        
        password = Prompt.ask("New Password (press Enter to leave unchanged)", default="")
        role = Prompt.ask("New Role (ADMIN/TEACHER/STUDENT or press Enter to leave unchanged)", default=user.get("role"), choices=["ADMIN", "TEACHER", "STUDENT"])

        pwd_arg = password if password.strip() else None
        
        self.api.update_user(user_id, password=pwd_arg, role=role)
        self.console.print("[green]✔ User account details updated successfully.[/green]")
        Prompt.ask("Press Enter to continue")

    def admin_delete_user(self):
        user_id_str = Prompt.ask("Enter User ID to delete")
        if not user_id_str.isdigit():
            self.console.print("[red]Invalid ID format.[/red]")
            Prompt.ask("Press Enter to continue")
            return
        
        user_id = int(user_id_str)
        user = self.api.get_user_by_id(user_id)

        confirm = Confirm.ask(
            f"[red]⚠️ Are you sure you want to permanently delete user {user.get('username')} (ID: {user_id})? This cannot be undone![/red]",
            default=False
        )

        if confirm:
            self.api.delete_user(user_id)
            self.console.print("[green]✔ User account deleted successfully.[/green]")
        else:
            self.console.print("[cyan]Deletion cancelled.[/cyan]")
        Prompt.ask("Press Enter to continue")

    def admin_export_data(self):
        self.console.print("\n[bold]Export Options:[/bold]")
        self.console.print("1. Export Students List")
        self.console.print("2. Export Grades List")
        data_choice = Prompt.ask("Select resource to export", choices=["1", "2"])

        format_choice = Prompt.ask("Select Export Format", choices=["CSV", "JSON"])
        filepath = Prompt.ask("Enter local destination file path (e.g. exports/students.csv)")

        if os.path.exists(filepath):
            overwrite = Confirm.ask(f"[yellow]File '{filepath}' already exists. Overwrite?[/yellow]", default=False)
            if not overwrite:
                self.console.print("[cyan]Export aborted.[/cyan]")
                Prompt.ask("Press Enter to continue")
                return

        # Fetch data
        with self.console.status("[bold green]Fetching data from database...[/bold green]"):
            data = self.api.get_students() if data_choice == "1" else self.api.get_grades()
            data_type = "students" if data_choice == "1" else "grades"

        if not data:
            self.console.print("[yellow]No data available to export.[/yellow]")
            Prompt.ask("Press Enter to continue")
            return

        with self.console.status("[bold green]Saving file...[/bold green]"):
            if format_choice == "CSV":
                success = DataExporter.export_to_csv(data, filepath, data_type)
            else:
                success = DataExporter.export_to_json(data, filepath)

        if success:
            self.console.print(f"[green]✔ Data exported successfully to: {filepath}[/green]")
        else:
            self.console.print("[red]❌ Export failed due to a file writing error.[/red]")
        Prompt.ask("Press Enter to continue")

    def import_grades_from_csv(self):
        self.console.print("\n[bold]Bulk Ingest Grades from CSV:[/bold]")
        filepath = Prompt.ask("Enter local CSV file path to upload (e.g. exports/grades.csv)")
        
        if not os.path.exists(filepath):
            self.console.print(f"[red]❌ Local file '{filepath}' does not exist.[/red]")
            Prompt.ask("Press Enter to continue")
            return
            
        res = None
        error_msg = None
        
        with self.console.status("[bold green]Uploading and processing CSV file on server...[/bold green]"):
            try:
                res = self.api.import_grades_csv(filepath)
            except Exception as e:
                error_msg = str(e)
                
        if res:
            message = res.get("message", "Ingestion completed.")
            logs = res.get("logs", [])
            self.console.print(f"\n[green]✔ {message}[/green]\n")
            if logs:
                self.console.print("[bold cyan]Server Ingestion Logs:[/bold cyan]")
                for log in logs:
                    self.console.print(f"  {log}")
            else:
                self.console.print("[gray]No server logs returned.[/gray]")
        else:
            self.console.print(f"[red]❌ Ingestion Failed: {error_msg}[/red]")
            
        Prompt.ask("\nPress Enter to return to menu")


    # ==================== TEACHER DASHBOARD ====================
    def show_teacher_dashboard(self):
        self.console.clear()
        self.console.print(Panel(
            f"[bold yellow]TEACHER DASHBOARD[/bold yellow] | Logged in as: [bold cyan]{self.session.username}[/bold cyan]",
            border_style="yellow"
        ))
        
        self.console.print("\n[bold]Operations Menu:[/bold]")
        self.console.print("1. View Student Directory")
        self.console.print("2. Search Student Profile by ID")
        self.console.print("3. Create New Student Record")
        self.console.print("4. Update Existing Student Profile")
        self.console.print("5. View All Grades")
        self.console.print("6. View Grades for Specific Student")
        self.console.print("7. Modify Student Grade & Feedback")
        self.console.print("8. Import Grades from CSV")
        self.console.print("9. Export System Data (CSV/JSON)")
        self.console.print("10. Log Out")
        self.console.print("11. Exit Portal")
        
        choice = Prompt.ask("\nSelect action", choices=[str(i) for i in range(1, 12)])
        
        try:
            if choice == "1":
                self.admin_view_students() # Re-use table rendering logic (includes search)
            elif choice == "2":
                self.admin_search_student()
            elif choice == "3":
                self.admin_create_student()
            elif choice == "4":
                self.teacher_update_student()
            elif choice == "5":
                self.admin_view_grades()
            elif choice == "6":
                self.admin_view_student_grades()
            elif choice == "7":
                self.admin_update_grade()
            elif choice == "8":
                self.import_grades_from_csv()
            elif choice == "9":
                self.admin_export_data()
            elif choice == "10":
                self.handle_logout()
            elif choice == "11":
                self.console.print("[cyan]Exiting application. Goodbye![/cyan]")
                sys.exit(0)
        except (APIError, APIConnectionError) as e:
            self.console.print(f"\n[red]Error executing operation: {e}[/red]\n")
            Prompt.ask("Press Enter to continue")

    def teacher_update_student(self):
        student_id_str = Prompt.ask("Enter Student ID to update")
        if not student_id_str.isdigit():
            self.console.print("[red]Invalid ID format.[/red]")
            Prompt.ask("Press Enter to continue")
            return
        
        student_id = int(student_id_str)
        student = self.api.get_student_by_id(student_id)

        self.console.print(f"\n[bold]Updating profile for {student.get('firstName')} {student.get('lastName')} (ID: {student_id})[/bold]")
        self.console.print("[yellow]Note: Address and Phone Number are secure fields and locked for TEACHER role.[/yellow]")
        self.console.print("[italic gray]Press Enter to keep current values.[/italic gray]\n")

        first_name = Prompt.ask("First Name", default=student.get("firstName"))
        last_name = Prompt.ask("Last Name", default=student.get("lastName"))
        email = Prompt.ask("Email Address", default=student.get("email"))
        
        # Display locked fields
        self.console.print(f"Phone Number [italic red][LOCKED][/italic red]: {student.get('phoneNumber')}")
        self.console.print(f"Home Address [italic red][LOCKED][/italic red]: {student.get('address')}")
        
        # Pass unchanged values to avoid 403 Forbidden on the backend
        phone_number = student.get("phoneNumber")
        address = student.get("address")

        res = self.api.update_student(student_id, first_name, last_name, email, phone_number, address)
        self.console.print(f"[green]✔ Student profile (ID: {res.get('id')}) updated successfully![/green]")
        Prompt.ask("Press Enter to continue")


    # ==================== STUDENT DASHBOARD ====================
    def show_student_dashboard(self):
        self.console.clear()
        self.console.print(Panel(
            f"[bold cyan]STUDENT SCORECARD PORTAL[/bold cyan] | Logged in as: [bold green]{self.session.username}[/bold green]",
            border_style="cyan"
        ))
        
        self.console.print("\n[bold]Operations Menu:[/bold]")
        self.console.print("1. View My Student Profile")
        self.console.print("2. View My Scorecard (Grades & Feedback)")
        self.console.print("3. Export My Data (CSV/JSON)")
        self.console.print("4. Log Out")
        self.console.print("5. Exit Portal")
        
        choice = Prompt.ask("\nSelect action", choices=["1", "2", "3", "4", "5"])
        
        try:
            if choice == "1":
                self.student_view_profile()
            elif choice == "2":
                self.student_view_scorecard()
            elif choice == "3":
                self.student_export_my_data()
            elif choice == "4":
                self.handle_logout()
            elif choice == "5":
                self.console.print("[cyan]Exiting application. Goodbye![/cyan]")
                sys.exit(0)
        except (APIError, APIConnectionError) as e:
            self.console.print(f"\n[red]Error executing operation: {e}[/red]\n")
            Prompt.ask("Press Enter to continue")

    def student_view_profile(self):
        students = self.api.get_students()
        if not students:
            self.console.print("[red]❌ Your student profile record could not be found on the server.[/red]")
            Prompt.ask("Press Enter to continue")
            return
        
        # Take first element (as student endpoint returns list of only their profile)
        student = students[0]
        self.console.print(Panel(
            f"[bold]Student Record ID:[/bold] {student.get('id')}\n"
            f"[bold]First Name:[/bold] {student.get('firstName')}\n"
            f"[bold]Last Name:[/bold] {student.get('lastName')}\n"
            f"[bold]Email / Account ID:[/bold] {student.get('email')}\n"
            f"[bold]Primary Phone:[/bold] {student.get('phoneNumber')}\n"
            f"[bold]Residential Address:[/bold] {student.get('address')}",
            title="My PCC Student Profile",
            border_style="cyan",
            padding=(1, 2)
        ))
        Prompt.ask("\nPress Enter to return to menu")

    def student_view_scorecard(self):
        grades = self.api.get_grades()
        if not grades:
            self.console.print("[yellow]No grade records found on your scorecard yet.[/yellow]")
            Prompt.ask("Press Enter to continue")
            return

        table = Table(title="My Pasadena City College Scorecard", border_style="cyan")
        table.add_column("Course Code", style="yellow")
        table.add_column("Course Name", style="white")
        table.add_column("Assignment", style="cyan")
        table.add_column("My Score", style="bold green", justify="right")
        table.add_column("Max Points", style="bold white", justify="right")
        table.add_column("Instructor Feedback", style="italic gray")

        for g in grades:
            assignment = g.get("assignment") or {}
            course = assignment.get("course") or {}
            
            table.add_row(
                course.get("courseCode", ""),
                course.get("courseName", ""),
                assignment.get("title", ""),
                f"{g.get('score'):.1f}" if g.get("score") is not None else "N/A",
                f"{assignment.get('maxPoints'):.1f}" if assignment.get("maxPoints") is not None else "N/A",
                g.get("feedback", "")
            )

        self.console.print(table)
        Prompt.ask("\nPress Enter to return to menu")

    def student_export_my_data(self):
        self.console.print("\n[bold]Select Data Resource to Export:[/bold]")
        self.console.print("1. Export My Student Profile (JSON only)")
        self.console.print("2. Export My Grade Report Scorecard (CSV/JSON)")
        data_choice = Prompt.ask("Select option", choices=["1", "2"])

        if data_choice == "1":
            format_choice = "JSON"
            filepath = Prompt.ask("Enter destination file path (e.g. exports/my_profile.json)")
        else:
            format_choice = Prompt.ask("Select Export Format", choices=["CSV", "JSON"])
            filepath = Prompt.ask("Enter destination file path (e.g. exports/my_scorecard.csv)")

        if os.path.exists(filepath):
            overwrite = Confirm.ask(f"[yellow]File '{filepath}' already exists. Overwrite?[/yellow]", default=False)
            if not overwrite:
                self.console.print("[cyan]Export aborted.[/cyan]")
                Prompt.ask("Press Enter to continue")
                return

        with self.console.status("[bold green]Retrieving data...[/bold green]"):
            data = self.api.get_students() if data_choice == "1" else self.api.get_grades()
            data_type = "students" if data_choice == "1" else "grades"

        if not data:
            self.console.print("[yellow]No data available to export.[/yellow]")
            Prompt.ask("Press Enter to continue")
            return

        with self.console.status("[bold green]Saving...[/bold green]"):
            if format_choice == "CSV":
                success = DataExporter.export_to_csv(data, filepath, data_type)
            else:
                success = DataExporter.export_to_json(data, filepath)

        if success:
            self.console.print(f"[green]✔ Successfully saved export to: {filepath}[/green]")
        else:
            self.console.print("[red]❌ Export failed.[/red]")
        Prompt.ask("Press Enter to continue")
