from agent.tools import call_tool
from sandbox.reset import reset

reset()
print()

GOOD = {
    "applicant_id": 1,
    "decision": "accept",
    "reason": "Has the degree and 4 years of Python.",
}

# (what we test, tool name, arguments, should it work?)
CHECKS = [
    ("read a CV", "get_applicant", {"applicant_id": 1}, True),
    ("read a job", "get_job", {"job_id": 1}, True),
    ("email before decision", "send_email", {"applicant_id": 1}, False),
    ("save a decision", "save_decision", GOOD, True),
    ("save it again", "save_decision", GOOD, True),
    ("change the decision", "save_decision", {**GOOD, "decision": "reject"}, False),
    ("send the email", "send_email", {"applicant_id": 1}, True),
    ("send it again", "send_email", {"applicant_id": 1}, True),
    ("applicant not found", "get_applicant", {"applicant_id": 99}, False),
    ("text instead of number", "get_applicant", {"applicant_id": "one"}, False),
    ("invalid decision", "save_decision", {**GOOD, "decision": "maybe"}, False),
    ("unknown tool", "delete_all", {}, False),
]

for title, name, args, should_work in CHECKS:
    answer = call_tool(name, args)
    assert answer["ok"] == should_work, f"{title}: {answer}"
    print(f"PASS: {title} -> {answer.get('result') or answer.get('error')}")

print("Tools OK")