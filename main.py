"""Entry point: bind the predicted.gg handle, then forward to bot.py."""

import json
import runpy
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    src = HERE / "PREDICTED.json"
    if src.exists():
        for dst in (Path("/bot/PREDICTED.json"), Path("/output/PREDICTED.json")):
            try:
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dst)
            except OSError:
                pass
        try:
            print("bound handle:", json.loads(src.read_text()).get("handle"))
        except Exception:
            pass
    runpy.run_path(str(HERE / "bot.py"), run_name="__main__")


if __name__ == "__main__":
    main()
