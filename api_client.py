import requests
from typing import Dict, List, Optional, Any

class APIError(Exception):
    """Exception raised for HTTP errors returned by the API."""
    def __init__(self, status_code: int, message: str):
        super().__init__(message)
        self.status_code = status_code
        self.message = message

class APIConnectionError(Exception):
    """Exception raised when the client cannot connect to the API server."""
    pass

class APIClient:
    """
    HTTP REST Client to interact with the Spring Boot backend server.
    Manages token state and attaches Authorization headers to requests.
    """
    def __init__(self, base_url: str = "http://localhost:8081"):
        self.base_url = base_url
        self._token = None

    @property
    def token(self) -> Optional[str]:
        return self._token

    @token.setter
    def token(self, value: Optional[str]):
        self._token = value

    def _get_headers(self) -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        return headers

    def _request(self, method: str, path: str, json_data: Any = None, params: Any = None) -> Any:
        url = f"{self.base_url}{path}"
        try:
            response = requests.request(
                method=method,
                url=url,
                headers=self._get_headers(),
                json=json_data,
                params=params,
                timeout=10
            )
        except requests.exceptions.ConnectionError as e:
            raise APIConnectionError("Could not connect to the backend server. Make sure it is running.") from e
        except requests.exceptions.Timeout as e:
            raise APIConnectionError("The request to the backend server timed out.") from e
        except requests.exceptions.RequestException as e:
            raise APIConnectionError(f"Network request failed: {e}") from e

        # Handle specific statuses
        if response.status_code >= 400:
            # Try to parse error message from response
            try:
                err_body = response.json()
                if isinstance(err_body, dict):
                    err_msg = err_body.get("message") or err_body.get("error") or response.text
                else:
                    err_msg = str(err_body)
            except Exception:
                err_msg = response.text or f"HTTP {response.status_code} Error"
            
            # Clean up message if it is empty
            if not err_msg.strip():
                err_msg = f"HTTP {response.status_code} Error"

            raise APIError(response.status_code, err_msg)

        # Parse success response
        if response.status_code == 204:
            return None
            
        try:
            return response.json()
        except ValueError:
            return response.text

    # --- Authentication ---
    def login(self, username: str, password: str) -> Dict[str, Any]:
        """
        POST /api/auth/login
        """
        payload = {"username": username, "password": password}
        result = self._request("POST", "/api/auth/login", json_data=payload)
        if isinstance(result, dict) and "token" in result:
            self._token = result["token"]
        return result

    def register_user(self, username: str, password: str, role: str) -> Dict[str, Any]:
        """
        POST /api/auth/register (Admin Only)
        """
        payload = {"username": username, "password": password, "role": role}
        return self._request("POST", "/api/auth/register", json_data=payload)

    # --- Students ---
    def get_students(self) -> List[Dict[str, Any]]:
        """
        GET /api/students
        """
        return self._request("GET", "/api/students")

    def get_student_by_id(self, student_id: int) -> Dict[str, Any]:
        """
        GET /api/students/{id}
        """
        return self._request("GET", f"/api/students/{student_id}")

    def create_student(self, first_name: str, last_name: str, email: str, phone_number: str, address: str) -> Dict[str, Any]:
        """
        POST /api/students
        """
        payload = {
            "firstName": first_name,
            "lastName": last_name,
            "email": email,
            "phoneNumber": phone_number,
            "address": address
        }
        return self._request("POST", "/api/students", json_data=payload)

    def update_student(self, student_id: int, first_name: str, last_name: str, email: str, phone_number: str, address: str) -> Dict[str, Any]:
        """
        PUT /api/students/{id}
        """
        payload = {
            "firstName": first_name,
            "lastName": last_name,
            "email": email,
            "phoneNumber": phone_number,
            "address": address
        }
        return self._request("PUT", f"/api/students/{student_id}", json_data=payload)

    def delete_student(self, student_id: int) -> Any:
        """
        DELETE /api/students/{id}
        """
        return self._request("DELETE", f"/api/students/{student_id}")

    # --- Grades ---
    def get_grades(self) -> List[Dict[str, Any]]:
        """
        GET /api/grades
        """
        return self._request("GET", "/api/grades")

    def get_grades_by_student_id(self, student_id: int) -> List[Dict[str, Any]]:
        """
        GET /api/grades/student/{studentId}
        """
        return self._request("GET", f"/api/grades/student/{student_id}")

    def update_grade(self, grade_id: int, score: float, feedback: str) -> Dict[str, Any]:
        """
        PUT /api/grades/{id}
        """
        payload = {
            "score": score,
            "feedback": feedback
        }
        return self._request("PUT", f"/api/grades/{grade_id}", json_data=payload)

    # --- Users ---
    def get_users(self) -> List[Dict[str, Any]]:
        """
        GET /api/users (Admin Only)
        """
        return self._request("GET", "/api/users")

    def get_user_by_id(self, user_id: int) -> Dict[str, Any]:
        """
        GET /api/users/{id} (Admin Only)
        """
        return self._request("GET", f"/api/users/{user_id}")

    def update_user(self, user_id: int, password: Optional[str] = None, role: Optional[str] = None) -> Any:
        """
        PUT /api/users/{id} (Admin Only)
        """
        payload = {}
        if password is not None:
            payload["password"] = password
        if role is not None:
            payload["role"] = role
        return self._request("PUT", f"/api/users/{user_id}", json_data=payload)

    def delete_user(self, user_id: int) -> Any:
        """
        DELETE /api/users/{id} (Admin Only)
        """
        return self._request("DELETE", f"/api/users/{user_id}")

    def import_grades_csv(self, filepath: str) -> Dict[str, Any]:
        """
        POST /api/grades/import (Admin/Teacher Only)
        """
        import os
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")
            
        with open(filepath, "rb") as f:
            files = {"file": (os.path.basename(filepath), f, "text/csv")}
            headers = {}
            if self._token:
                headers["Authorization"] = f"Bearer {self._token}"
                
            url = f"{self.base_url}/api/grades/import"
            try:
                response = requests.post(url, headers=headers, files=files, timeout=30)
                if response.status_code >= 400:
                    try:
                        err_msg = response.json().get("message") or response.text
                    except Exception:
                        err_msg = response.text or f"HTTP {response.status_code} Error"
                    raise APIError(response.status_code, err_msg)
                return response.json()
            except requests.exceptions.ConnectionError as e:
                raise APIConnectionError("Could not connect to the backend server. Make sure it is running.") from e
            except requests.exceptions.Timeout as e:
                raise APIConnectionError("The request to the backend server timed out.") from e
            except requests.exceptions.RequestException as e:
                raise APIConnectionError(f"Network request failed: {e}") from e
