import json
from datetime import datetime
from pathlib import Path

LOG_PATH = Path(__file__).parent.parent / "logs" / "calls.jsonl"


def log_call(tool, args, output, seconds, approved):
    """Add one line to the log file for each tool call."""
    LOG_PATH.parent.mkdir(exist_ok=True)
    line = {
        "time": datetime.now().isoformat(timespec="seconds"),
        "tool": tool,
        "input": args,
        "output": output,
        "seconds": round(seconds, 4),
        "approved": approved,  # True, False, or None if no approval was needed
    }
    with open(LOG_PATH, "a", encoding="utf-8") as file:
        file.write(json.dumps(line) + "\n")