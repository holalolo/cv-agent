from agent.checkpoint import run_tool
from sandbox.reset import reset

reset()
answer = run_tool("save_decision", {
    "applicant_id": 1,
    "decision": "accept",
    "reason": "Has the degree and 4 years of Python.",
})
print(answer)