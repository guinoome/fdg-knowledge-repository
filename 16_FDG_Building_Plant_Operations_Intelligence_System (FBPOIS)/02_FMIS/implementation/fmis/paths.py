import os
from pathlib import Path


def default_app_database_path() -> str:
    """The desktop app's database: the per-user local application data folder (shared by app.py and fmis.admin)."""
    local_appdata = os.getenv("LOCALAPPDATA")
    base_dir = Path(local_appdata) / "FDG_FMIS" if local_appdata else Path.home() / ".fdg_fmis"
    base_dir.mkdir(parents=True, exist_ok=True)
    return str(base_dir / "fmis_local.db")
