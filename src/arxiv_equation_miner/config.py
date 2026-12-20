from pathlib import Path

# ROOT= Path.cwd().parent
ROOT = Path(__file__).resolve().parents[2]
DATA= ROOT/"data"
RAW= DATA/"raw"
UNI_EMAIL="n.wijesooriya-arachchige@oth-aw.de"
HEADERS = {f"User-Agent": "student-project (contact: {UNI_EMAIL})"}
EXAM_ID = 27
SEED=EXAM_ID * 10
DELAY=15
DATA_DIR = DATA
RAW_DIR = RAW
HEADERS = {"User-Agent": f"student-project (contact: {UNI_EMAIL})"}
