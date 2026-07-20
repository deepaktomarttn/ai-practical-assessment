from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_DIR.parent.parent
DATABASE_DIR = PROJECT_ROOT / "database"
DEFAULT_DATABASE_PATH = DATABASE_DIR / "app.db"
