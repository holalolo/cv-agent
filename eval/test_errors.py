"""One test for each class of error in errors.md."""
import sqlite3
from contextlib import closing

from agent.loop import run_agent
from agent.tools import call_tool
from eval.fake_model import follow_script, say, use_tool
from sandbox.reset import DB_PATH, reset

READ_CV = use_tool("get_applicant", applicant_id=1)
READ_JOB = use_tool("get_job", job_id=1)
SAVE = use_tool("save_decision", applicant_id=1, decision="accept",
                reason="Meets all the job rules.")
EMAIL = use_tool("send_email", applicant_id=1)
END = say("Finished.")
TOOL_DOWN = {"ok": False, "error": "The database is not available. Try again."}


def yes(name, args):
    return True


def count(table):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def break_tool(tool, times):
    """Make one tool fail a number of times, then work again."""
    left = [times]

    def call(name, args):
        if name == tool and left[0] > 0:
            left[0] -= 1
            return TOOL_DOWN
        return call_tool(name, args)

    return call


def run(*moves, applicant=1, **options):
    options.setdefault("ask", yes)
    return run_agent(applicant, ask_model=follow_script(*moves), wait=0, **options)


def test_1_tool_down():
    result = run(READ_CV, READ_JOB, READ_JOB, SAVE, EMAIL, END,
                 call=break_tool("get_job", times=1))
    assert [step["ok"] for step in result["path"]] == [True, False, True, True, True]
    assert result["status"] == "done" and count("outbox") == 1


def test_2_timeout():
    # Another program locks the database, so the tool gives up after 5 seconds
    with closing(sqlite3.connect(DB_PATH)) as other:
        other.execute("BEGIN EXCLUSIVE")
        assert call_tool("get_job", {"job_id": 1}) == TOOL_DOWN
        other.rollback()
    assert call_tool("get_job", {"job_id": 1})["ok"]


def test_3_bad_arguments():
    bad = use_tool("save_decision", applicant_id=1, decision="maybe", reason="I am not sure.")
    result = run(READ_CV, READ_JOB, bad, SAVE, EMAIL, END)
    assert result["path"][2]["ok"] is False
    assert result["status"] == "done" and count("decisions") == 1


def test_4_empty_result():
    result = run(use_tool("get_applicant", applicant_id=99), END, applicant=99)
    assert result["path"][0]["ok"] is False
    assert count("decisions") == 0 and count("outbox") == 0


def test_5_wrong_tool():
    result = run(use_tool("delete_all"), EMAIL, READ_CV, READ_JOB, SAVE, EMAIL, END)
    assert [step["ok"] for step in result["path"][:2]] == [False, False]
    assert result["status"] == "done" and count("outbox") == 1


def test_6_loop():
    result = run(*[READ_JOB] * 100)
    assert result["status"] == "stopped" and result["steps"] == 8


def test_7_user_changes_mind():
    # Yes to the decision, then no to the email
    result = run(READ_CV, READ_JOB, SAVE, EMAIL, END,
                 ask=lambda name, args: name == "save_decision")
    assert result["status"] == "done"
    assert count("decisions") == 1 and count("outbox") == 0

    # After a no, the AI must not get the chance to try the opposite decision
    reset()
    questions = []

    def always_no(name, args):
        questions.append(name)
        return False

    opposite = use_tool("save_decision", applicant_id=1, decision="reject",
                        reason="The human did not want to accept.")
    result = run(READ_CV, READ_JOB, SAVE, opposite, END, ask=always_no)
    assert questions == ["save_decision"]  # asked only once
    assert len(result["path"]) == 3 and count("decisions") == 0


def test_8_ai_model_down():
    down = ConnectionError("no internet")
    result = run(READ_CV, down, READ_JOB, SAVE, EMAIL, END)
    assert result["status"] == "done"  # one failure: it recovers
    result = run(down, down, down)
    assert result["status"] == "failed"  # three failures: it gives up


def test_9_partial_failure():
    # The email fails after the decision is saved
    result = run(READ_CV, READ_JOB, SAVE, EMAIL, END, call=break_tool("send_email", times=1))
    assert count("decisions") == 1 and count("outbox") == 0
    # We start the same task again: nothing is done twice
    result = run(READ_CV, READ_JOB, SAVE, EMAIL, END)
    assert result["status"] == "done"
    assert count("decisions") == 1 and count("outbox") == 1


if __name__ == "__main__":
    tests = [value for name, value in list(globals().items()) if name.startswith("test_")]
    passed = []
    for test in tests:
        reset()
        test()
        passed.append(test.__name__)
    print("\n--- RESULT ---")
    for name in passed:
        print("PASS:", name)
    print("Errors OK")
