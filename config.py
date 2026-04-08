from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "dados.db"
SERIAL_PORT = "COM3"
SERIAL_BAUDRATE = 9600
API_URL = "http://127.0.0.1:5000/leituras"
DEFAULT_LIMIT = 50
