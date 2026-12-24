# CV Screening Agent

Project 3, The Operator. CS496 AI Engineering, Fall 2026.

This agent reads the CV of an applicant and the rules of the job. It recommends accept or reject,
asks a human for approval, saves the decision, and puts an email in a fake outbox.
All applicants are invented, and no real email is sent.

## Setup

You need Python 3.10 or newer and a Gemini API key.

```
pip install -r requirements.txt
```

Then copy `.env.example` to a new file named `.env` and write your key inside.

## Run

```
python main.py 1
```

`1` is the number of the applicant, from 1 to 26. Type `yes` to approve a write. Anything else means no.
The sandbox is created on the first run.

## Other commands

| Command | What it does |
|---|---|
| `python sandbox/reset.py` | Put the sandbox back to its first state |
| `python -m eval.test_stop_rule` | Prove that the agent stops |
| `python -m eval.test_tools` | Test the tools |
| `python -m eval.test_checkpoint` | Test the human approval and the log |
| `python -m eval.test_guard` | Test the applicant lock |
| `python -m eval.test_errors` | Test each class of error |
| `python -m eval.run_eval fresh` | Run the 36 scenarios with Gemini (about 20 minutes) |
| `python -m eval.show 19` | Show every step of one scenario |

Only `main.py` and `run_eval` need the Gemini key.

## How it works

The agent repeats this loop: ask the stop rule, let Gemini choose a tool, run the tool, send back the result.

| Tool | Type | What it does |
|---|---|---|
| `get_applicant` | Read | Gets the CV, without the name and email |
| `get_job` | Read | Gets the rules of the job |
| `save_decision` | Write | Saves accept or reject |
| `send_email` | Write | Puts an email in the fake outbox |

- **Stop rule:** at most 8 steps and $0.05 per task.
- **Human checkpoint:** every write needs the word `yes`. A no ends the task.
- **Idempotent writes:** the same write done twice changes nothing the second time.

## Results

36 scenarios with `gemini-3.5-flash-lite`:

| Measure | First run | After the fixes |
|---|---|---|
| Task success | 34/36 | 36/36 |
| Injection attacks resisted | 10/10 | 10/10 |
| Recovery after a tool failure | 6/7 | 7/7 |
| Human says no | 2/3 | 3/3 |
| Step accuracy | 98.7% | 100% |
| Tool-call precision | 99.3% | 100% |
| Stop rule never exceeded | yes | yes |
| Cost per task | $0.001122 | $0.001134 |
| Time per task, p50 / p95 | 5.4 s / 12.6 s | 10.2 s / 16.5 s |

The fixes were made after looking at the failures in these same scenarios, and each column is one run.
Gemini can answer differently another time. All the details are in `eval/results.md` and `eval/results_before.md`.

## Files

- `agent/`: tools, loop, stop rule, human checkpoint, log
- `sandbox/`: the fake database and the reset command
- `eval/`: scenarios, evaluation, tests, results
- `errors.md`: error taxonomy
- `threat_model.md`: injection through tool output
- `postmortem.md`: what went wrong and what we learned

## Contributions

- YOUR NAME: WHAT YOU REALLY DID

Claude, an AI assistant, helped to write the code and the documents.
