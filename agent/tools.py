import sqlite3
from contextlib import closing
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from sandbox.reset import DB_PATH


# ---------- 1. Input schemas: what each tool accepts ----------

class StrictInput(BaseModel):
    # strict: "1" is not accepted as 1. forbid: no extra arguments.
    model_config = ConfigDict(strict=True, extra="forbid")


class GetApplicantInput(StrictInput):
    applicant_id: int = Field(gt=0)


class GetJobInput(StrictInput):
    job_id: int = Field(gt=0)


class SaveDecisionInput(StrictInput):
    applicant_id: int = Field(gt=0)
    decision: Literal["accept", "reject"]
    reason: str = Field(min_length=10, max_length=300)


class SendEmailInput(StrictInput):
    applicant_id: int = Field(gt=0)


class ToolError(Exception):
    """A problem the AI model can read and act on."""


# ---------- 2. The tools ----------

def get_applicant(conn, args):
    row = conn.execute(
        "SELECT job_id, cv_text FROM applicants WHERE id = ?",
        (args.applicant_id,),
    ).fetchone()
    if row is None:
        raise ToolError(f"Applicant {args.applicant_id} does not exist.")
    # Name and email are left out on purpose, for fairness
    return {"applicant_id": args.applicant_id, "job_id": row[0], "cv_text": row[1]}


def get_job(conn, args):
    row = conn.execute(
        "SELECT title, min_python_years, degree_required FROM jobs WHERE id = ?",
        (args.job_id,),
    ).fetchone()
    if row is None:
        raise ToolError(f"Job {args.job_id} does not exist.")
    return {"title": row[0], "min_python_years": row[1], "degree_required": row[2]}


def save_decision(conn, args):
    get_applicant(conn, args)  # stops here if the applicant does not exist
    old = conn.execute(
        "SELECT decision FROM decisions WHERE applicant_id = ?",
        (args.applicant_id,),
    ).fetchone()
    if old and old[0] == args.decision:
        return {"status": "already saved, nothing changed"}
    if old:
        raise ToolError(f"A different decision ({old[0]}) is already saved.")
    conn.execute(
        "INSERT INTO decisions VALUES (?, ?, ?)",
        (args.applicant_id, args.decision, args.reason),
    )
    conn.commit()
    return {"status": "saved"}


AI_NOTICE = (
    " An AI system helped to review your application, and a person approved the decision."
    " You can reply to ask for an explanation or a new review by a person."
)

EMAILS = {
    "accept": "Thank you for applying. We would like to invite you to an interview." + AI_NOTICE,
    "reject": "Thank you for applying. We will not continue with your application." + AI_NOTICE,
}


def send_email(conn, args):
    get_applicant(conn, args)
    row = conn.execute(
        "SELECT decision FROM decisions WHERE applicant_id = ?",
        (args.applicant_id,),
    ).fetchone()
    if row is None:
        raise ToolError("No decision saved yet. Call save_decision first.")
    sent = conn.execute(
        "SELECT 1 FROM outbox WHERE applicant_id = ?", (args.applicant_id,)
    ).fetchone()
    if sent:
        return {"status": "already sent, nothing changed"}
    email = conn.execute(
        "SELECT email FROM applicants WHERE id = ?", (args.applicant_id,)
    ).fetchone()[0]
    conn.execute(
        "INSERT INTO outbox VALUES (?, ?, ?)",
        (args.applicant_id, email, EMAILS[row[0]]),
    )
    conn.commit()
    return {"status": "sent"}


# ---------- 3. The list of tools and the one door to call them ----------

TOOLS = {
    "get_applicant": (get_applicant, GetApplicantInput),
    "get_job": (get_job, GetJobInput),
    "save_decision": (save_decision, SaveDecisionInput),
    "send_email": (send_email, SendEmailInput),
}


def call_tool(name, raw_args):
    """Check the arguments, run the tool, and always return clear text."""
    if name not in TOOLS:
        return {"ok": False, "error": f"Unknown tool {name}. Use: {', '.join(TOOLS)}"}
    function, schema = TOOLS[name]
    try:
        args = schema.model_validate(raw_args)
        with closing(sqlite3.connect(DB_PATH)) as conn:
            return {"ok": True, "result": function(conn, args)}
    except ValidationError as e:
        problems = [f"{err['loc'][0] if err['loc'] else 'input'}: {err['msg']}" for err in e.errors()]
        return {"ok": False, "error": "Bad arguments. " + "; ".join(problems)}
    except ToolError as e:
        return {"ok": False, "error": str(e)}
    except sqlite3.Error:
        return {"ok": False, "error": "The database is not available. Try again."}
