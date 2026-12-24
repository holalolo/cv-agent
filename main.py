import sys

from agent.loop import run_agent

if len(sys.argv) != 2 or not sys.argv[1].isdigit():
    print("Use it like this: python main.py 1")
    sys.exit(1)

result = run_agent(int(sys.argv[1]))

print("\n--- RESULT ---")
print("Status:", result["status"])
print("Answer:", result["text"])
print("Steps:", result["steps"])
print(f"Cost: ${result['cost']:.6f}")