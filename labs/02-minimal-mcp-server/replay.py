"""Replay fixed lab messages over pipes, with one outstanding request."""

import subprocess
import sys
from pathlib import Path
from threading import Timer

LAB = Path(__file__).parent


def replay():
    lines = (LAB / "requests.jsonl").read_text(encoding="utf-8").splitlines()
    with subprocess.Popen(
        [sys.executable, str(LAB / "server.py")],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        encoding="utf-8",
    ) as child:
        deadline = Timer(30, child.kill)
        deadline.start()
        try:
            for line in lines:
                print(">", line, file=sys.stderr)
                child.stdin.write(line + "\n")
                child.stdin.flush()
                reply = child.stdout.readline()
                if not reply:
                    raise RuntimeError("Server exited or timed out before replying")
                print(reply, end="", flush=True)
            child.stdin.close()
            if child.wait() != 0:
                raise RuntimeError("Server shutdown failed or timed out")
        finally:
            deadline.cancel()
            if child.poll() is None:
                child.kill()


if __name__ == "__main__":
    replay()
