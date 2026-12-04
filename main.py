# main.py — news-image-20261204 entrypoint (Python 3.13, standard library only).
# Copies the pre-rendered front page (entry.png, drawn at build time with real
# fonts by render.py in this repository) to the grader's output directory.
# Deterministic: the same bytes every run; no network, no randomness.
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    src = os.path.join(HERE, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
