from pathlib import Path
import random


current_file = Path(__file__).resolve()

ROOT_DIR = current_file.parent.parent.parent

folder = ROOT_DIR / "app" / "data" / "user_avatars_defaults"

def random_avatar():
    avatar = random.choice([f.name for f in folder.iterdir() if f.is_file()])
    return avatar


print(random_avatar())