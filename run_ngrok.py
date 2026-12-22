"""Start the app and share it through a public ngrok URL."""
import os
import subprocess
import sys

from pyngrok import ngrok

PORT = 8501


def main():
    token = os.getenv("NGROK_AUTHTOKEN")
    if not token:
        sys.exit("Set NGROK_AUTHTOKEN first (see README).")
    ngrok.set_auth_token(token)
    app = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "app.py",
                            "--server.port", str(PORT), "--server.headless", "true"])
    try:
        print("Public URL:", ngrok.connect(PORT).public_url)
        app.wait()
    except KeyboardInterrupt:
        pass
    finally:
        app.terminate()
        ngrok.kill()


if __name__ == "__main__":
    main()
