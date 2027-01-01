"""Start the other agent on a request, wait for it to finish and save its report.

    python ask.py REQUEST REPORT [DIR]

REQUEST is a file with the whole request, because every run is a new agent that remembers nothing.
REPORT is the file for its report. DIR is where it works, by default the current directory.
"""

import json
import os
import pathlib
import sys
import time

if len(sys.argv) not in (3, 4):
    sys.exit(__doc__)
request, report = map(pathlib.Path, sys.argv[1:3])
post = pathlib.Path(__file__).resolve().parent / "post"
number = len(list(post.glob("*.request"))) + 1
part = post / f"{number}.part"
part.write_text(json.dumps({"text": request.read_text(encoding="utf-8"),
                            "dir": os.path.abspath(sys.argv[3] if len(sys.argv) == 4 else ".")}), encoding="utf-8")
part.rename(post / f"{number}.request")
answer = post / f"{number}.report"
for _ in range(600):
    if answer.exists():
        report.write_text(answer.read_text(encoding="utf-8"), encoding="utf-8")
        print(f"The agent has finished. Report: {report}")
        sys.exit(0)
    time.sleep(0.1)
sys.exit("The agent did not finish in time.")
