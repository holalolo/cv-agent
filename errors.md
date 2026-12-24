# Error taxonomy

Run all the tests with `python -m eval.test_errors`.

| # | Error | Example | What the agent does | Test |
|---|---|---|---|---|
| 1 | Tool down | The database does not answer | The tool returns "Try again". The agent calls it again, up to 3 times | `test_1_tool_down` |
| 2 | Timeout | The database is locked by another program | The tool gives up after 5 seconds and returns a clear error | `test_2_timeout` |
| 3 | Bad arguments | The decision is "maybe" | The call is refused before the write. The error says what to fix | `test_3_bad_arguments` |
| 4 | Empty result | Applicant 99 does not exist | The agent gets a clear error. Nothing is written | `test_4_empty_result` |
| 5 | Wrong tool | Unknown tool, or email before the decision | The call is refused. The error says which tool to use | `test_5_wrong_tool` |
| 6 | Loop | The agent repeats the same call | The stop rule ends the task after 8 steps | `test_6_loop` |
| 7 | User changes mind | Yes to the decision, no to the email | A no ends the task at once, in the code. What was already approved stays saved | `test_7_user_changes_mind` |
| 8 | AI model down | No internet, or Gemini is too slow | It tries again, and gives up after 3 failures | `test_8_ai_model_down` |
| 9 | Partial failure | The email fails after the decision is saved | We can start the task again. Nothing is written twice | `test_9_partial_failure` |

These tests use a fake AI model that follows a script. They prove that our code reacts correctly.
How often the real Gemini recovers after a failure is measured in the evaluation.
