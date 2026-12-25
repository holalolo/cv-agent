import os
import sys

from agent.loop import run_agent
from sandbox.reset import DB_PATH, reset

if len(sys.argv) != 2 or not sys.argv[1].isdigit():
    print("Use it like this: python main.py 1")
    sys.exit(1)

if not os.getenv("GEMINI_API_KEY") or not os.getenv("GEMINI_MODEL"):
    print("The Gemini key is missing. Copy .env.example to .env and add your key.")
    sys.exit(1)

if not DB_PATH.exists():
    reset()  # first run on this computer: create the sandbox

print("NOTICE: this is an AI agent. It can make mistakes and it only recommends.")
print("Read the CV and the job rules yourself before you type yes.\n")

result = run_agent(int(sys.argv[1]))

print("\n--- RESULT ---")
print("Status:", result["status"])
print("Answer:", result["text"])
print("Steps:", result["steps"])
print(f"Cost: ${result['cost']:.6f}")
