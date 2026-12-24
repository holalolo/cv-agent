import time

from pydantic import ValidationError

from agent.logger import log_call
from agent.tools import TOOLS, call_tool

# Only these tools run without approval. Everything else needs a yes.
READ_TOOLS = {"get_applicant", "get_job"}


def ask_human(name, args):
    """Show the write and wait. Only the word yes counts as a yes."""
    print("\n--- APPROVAL NEEDED ---")
    print("Tool:", name)
    for key, value in args.items():
        print(f"  {key}: {value}")
    return input("Do this? (yes/no): ").strip().lower() == "yes"


def is_valid(name, args):
    if name not in TOOLS:
        return False
    try:
        TOOLS[name][1].model_validate(args)
        return True
    except ValidationError:
        return False


def run_tool(name, args, ask=ask_human, only_applicant=None, call=call_tool):
    """The agent must use this function, never call_tool directly.
    The tests can replace call with a broken version to see what happens."""
    start = time.perf_counter()
    approved = None
    target = args.get("applicant_id")

    if only_applicant and target is not None and target != only_applicant:
        # The AI wants to touch another person: refuse without asking
        output = {"ok": False, "error": f"Blocked. You may only work on applicant {only_applicant}."}
    else:
        # Do not bother the human with a call that will be refused anyway
        if name not in READ_TOOLS and is_valid(name, args):
            approved = ask(name, args)
        if approved is False:
            output = {"ok": False, "error": "The human said no. Do not try again. Finish now."}
        else:
            output = call(name, args)

    log_call(name, args, output, time.perf_counter() - start, approved)
    return output
