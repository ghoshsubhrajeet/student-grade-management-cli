import sys
from api_client import APIClient
from session_manager import SessionManager
from cli_panel import CLIPanel

def main():
    try:
        # Initialize Core Components
        api_client = APIClient(base_url="http://localhost:8081")
        session_manager = SessionManager(filename=".pcc_session.json")
        
        # Initialize and Run UI Panel
        panel = CLIPanel(api_client, session_manager)
        panel.run()

    except KeyboardInterrupt:
        print("\n\n[System] Session interrupted by user. Exiting PCC Grade Portal...")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n[Fatal Error] An unexpected error occurred: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
