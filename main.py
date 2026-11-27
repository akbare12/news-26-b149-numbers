#!/usr/bin/env python3
"""news-image-20261126 entry runner (b149, layout V145 'Mosaic L').

Stdlib only: the grader runs with no third-party packages installed, so
this file imports nothing but os/shutil. The image itself is rendered at
build time by gen.py (PIL) and committed as entry.png; this runner only
copies that file into the grader's output directory.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)
    # Confirm the copy landed where the grader expects it.
    assert os.path.isfile(dst) and os.path.getsize(dst) > 0, "copy failed"
    print("wrote", dst)


if __name__ == "__main__":
    main()
