from pathlib import Path

ROOT= Path.cwd().parent
DATA= ROOT/"data"
RAW= DATA/"raw"
UNI_EMAIL="n.wijesooriya-arachchige@oth-aw.de"
HEADERS = {f"User-Agent": "student-project (contact: {UNI_EMAIL})"}
EXAM_ID = 27
SEED=EXAM_ID * 10