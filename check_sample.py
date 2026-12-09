#!/usr/bin/env python3
"""Check main.py on sample.txt: stdin/stdout mode and file mode.

Expected answers for sample.txt: 70 and 11.
File mode is exercised via KNAPSACK_INPUT_DIR / KNAPSACK_OUTPUT_DIR
(temp dirs), which main.py honours; the grader uses /input and /output.
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "main.py")
SAMPLE = os.path.join(HERE, "sample.txt")
EXPECTED = "70\n11\n"


def run(args, **kw):
    return subprocess.run([sys.executable, MAIN] + args, **kw)


def main():
    with open(SAMPLE, "rb") as f:
        sample = f.read()

    # 1. stdin/stdout fallback mode
    r = run([], input=sample, capture_output=True)
    assert r.returncode == 0, r.stderr.decode()
    got = r.stdout.decode()
    assert got == EXPECTED, f"stdin mode: got {got!r}, want {EXPECTED!r}"
    print("stdin/stdout mode: OK (70, 11)")

    # 2. file mode via temp dirs
    with tempfile.TemporaryDirectory() as d:
        in_dir = os.path.join(d, "input")
        out_dir = os.path.join(d, "output")
        os.mkdir(in_dir)
        with open(os.path.join(in_dir, "sample.in"), "wb") as f:
            f.write(sample)
        env = dict(os.environ, KNAPSACK_INPUT_DIR=in_dir,
                   KNAPSACK_OUTPUT_DIR=out_dir)
        r = run([], capture_output=True, env=env)
        assert r.returncode == 0, r.stderr.decode()
        with open(os.path.join(out_dir, "sample.out")) as f:
            got = f.read()
        assert got == EXPECTED, f"file mode: got {got!r}, want {EXPECTED!r}"
    print("file mode: OK (70, 11)")
    print("check_sample.py: PASS")


if __name__ == "__main__":
    main()
