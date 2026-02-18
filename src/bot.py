import os
import pymumble_py3
from dotenv import load_dotenv

load_dotenv()

class MumbleBot:
    def __init__(self):
        self.host = os.getenv("MUMBLE_HOST", "localhost")
        self.port = int(os.getenv("MUMBLE_PORT", 64738))
        self.user = os.getenv("MUMBLE_USER", "NexusStreamBot")
        self.password = os.getenv("MUMBLE_PASSWORD", "")
        self.mumble = None

    def connect(self):
        try:
            self.mumble = pymumble_py3.Mumble(
                self.host, 
                self.user, 
                port=self.port, 
                password=self.password,
                reconnect=True
            )
            self.mumble.start()
            self.mumble.is_ready()
            print(f"Bot connected to {self.host}:{self.port} as {self.user}")
        except Exception as e:
            print(f"Connection failed: {e}. The bot will attempt to reconnect automatically.")

    def send_message(self, message):
        if self.mumble and self.mumble.is_alive():
            self.mumble.my_channel().send_text_message(message)

    def play_audio(self, audio_path):
        # Implementation for playing audio via pymumble
        # Note: requires audio processing (e.g. via opus)
        pass
