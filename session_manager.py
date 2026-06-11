import os
import json

class SessionManager:
    """
    Manages user session token, username, and role.
    Supports secure session storage using a hidden local JSON file in the user's home directory.
    """
    def __init__(self, filename=".pcc_session.json"):
        self.session_file = os.path.join(os.path.expanduser("~"), filename)
        self.token = None
        self.username = None
        self.role = None

    def save_session(self, token: str, username: str, role: str) -> bool:
        """
        Saves session credentials locally.
        """
        self.token = token
        self.username = username
        self.role = role
        try:
            session_data = {
                "token": token,
                "username": username,
                "role": role
            }
            # Restrict file permissions on Unix systems if needed (not applicable directly to standard Windows writes, but good practice)
            with open(self.session_file, "w", encoding="utf-8") as f:
                json.dump(session_data, f, indent=4)
            return True
        except Exception:
            return False

    def load_session(self) -> tuple:
        """
        Loads cached session credentials if they exist.
        Returns:
            tuple: (token, username, role) or (None, None, None)
        """
        if not os.path.exists(self.session_file):
            return None, None, None
        
        try:
            with open(self.session_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.token = data.get("token")
                self.username = data.get("username")
                self.role = data.get("role")
                return self.token, self.username, self.role
        except Exception:
            self.clear_session()
            return None, None, None

    def clear_session(self) -> bool:
        """
        Clears current session and deletes the session file.
        """
        self.token = None
        self.username = None
        self.role = None
        try:
            if os.path.exists(self.session_file):
                os.remove(self.session_file)
            return True
        except Exception:
            return False
