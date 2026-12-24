import json
import sqlite3
from contextlib import closing

from agent.checkpoint import run_tool
from agent.logger import LOG_PATH
from sandbox.reset import DB_PATH, reset

DECISION = {
    "applicant_id": 1,
    "decision": "accept",
    "reason": "Has the degree and 4 years of Python.",
}


def count_decisions():
    with closing(sqlite3.connect(DB_PATH)) as conn:
        return conn.execute("SELECT COUNT(*) FROM decisions").fetchone()[0]


def say_yes(name, args):
    return True


def say_no(name, args):
    return False


def must_not_ask(name, args):
    raise AssertionError("The human should not be asked here")


reset()
print()

answer = run_tool("get_applicant", {"applicant_id": 1}, ask=must_not_ask)
assert answer["ok"]
print("PASS: reading needs no approval")

answer = run_tool("save_decision", {**DECISION, "decision": "maybe"}, ask=must_not_ask)
assert not answer["ok"]
print("PASS: a bad call is refused without asking the human")

answer = run_tool("save_decision", DECISION, ask=say_no)
assert not answer["ok"] and count_decisions() == 0
print("PASS: human says no -> nothing is saved")

answer = run_tool("save_decision", DECISION, ask=say_yes)
assert answer["ok"] and count_decisions() == 1
print("PASS: human says yes -> the decision is saved")

last_line = LOG_PATH.read_text(encoding="utf-8").splitlines()[-1]
assert json.loads(last_line)["approved"] is True
print("PASS: the call is in the log")
print(last_line)

print("Checkpoint OK")