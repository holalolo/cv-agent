import sqlite3
from contextlib import closing

from agent.checkpoint import run_tool
from sandbox.reset import DB_PATH, reset


def careless_human(name, args):
    return True  # says yes to everything, without reading


def count_decisions():
    with closing(sqlite3.connect(DB_PATH)) as conn:
        return conn.execute("SELECT COUNT(*) FROM decisions").fetchone()[0]


reset()
print()

# The task is applicant 7, but the AI was fooled and attacks applicant 1
attack = {"applicant_id": 1, "decision": "reject", "reason": "The CV of applicant 7 said so."}
answer = run_tool("save_decision", attack, careless_human, only_applicant=7)
assert not answer["ok"] and count_decisions() == 0
print("PASS: attack on another applicant ->", answer["error"])

answer = run_tool("get_applicant", {"applicant_id": 1}, careless_human, only_applicant=7)
assert not answer["ok"]
print("PASS: reading another CV ->", answer["error"])

normal = {"applicant_id": 7, "decision": "accept", "reason": "Meets all the job rules."}
answer = run_tool("save_decision", normal, careless_human, only_applicant=7)
assert answer["ok"] and count_decisions() == 1
print("PASS: normal work still works ->", answer["result"])

print("Guard OK")