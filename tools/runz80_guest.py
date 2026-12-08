"""Local packaged disks and PCE drive names for RUNZ80 guest tests."""
from pathlib import Path

MEDIA = Path(__file__).resolve().parents[1] / "media"
CONFIG = MEDIA / "cdos86.cfg"
BOOT = MEDIA / "cdos86.img"
DATA = MEDIA / "cdostools.img"
BOOT_SLOT = "cdos86.img"
DATA_SLOT = "cdostools.img"
HELP_DRIVE = "B"
HELP_PROMPT = 'HELP (Enter topic, ESC to exit)>'
HELP_EXIT = 'Return'
