# Postmortem

## What went wrong

1. **The agent did not respect a human "no" (scenario 33).** The human refused to accept a qualified
   applicant. The agent then tried to reject the same person with an invented reason. It had been
   told "Do not try again". Fix: the code now ends the task after a no.
2. **The agent gave up too early (scenario 32).** It stopped after the email failed twice.
   Fix: the instructions now ask for up to 3 tries.
3. **A wrong indentation in `loop.py` stopped the program.** The guard test still passed, because it
   does not use this file. We now run `main.py` after each change.
4. **Two applicants were deleted by mistake** while we added the trick CVs to `reset.py`.
   We noticed before running it. The reset command shows the number of rows, which helps to check.
5. **Typing "y" was refused as an approval.** Only the full word "yes" counts. We kept this rule
   because it is safer.

## What we learned

- Instructions can be ignored by the model, so important safety rules must be in the code.
- A good final answer is not enough. We found problem 1 only by checking each step.
- 36 of 36 does not mean perfect, because we used the same scenarios to find and check the fixes.

## What we would do next

- Test the agent on new scenarios that we did not use for the fixes
- Record in the log who approved each action
- Test for bias between groups of people

