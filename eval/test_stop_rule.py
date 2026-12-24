from agent.stop_rule import StopRule


def run_endless_agent(rule, step_cost):
    """A fake agent that never finishes by itself."""
    for _ in range(1000):  # safety net, so a broken rule cannot freeze the test
        if not rule.allow_step(step_cost):
            return
        rule.add_cost(step_cost)


def test_max_steps():
    rule = StopRule(max_steps=8, max_cost=100)
    run_endless_agent(rule, step_cost=0.001)
    assert rule.steps == 8
    assert rule.reason == "max steps reached"
    print("PASS: stopped after", rule.steps, "steps")


def test_max_cost():
    rule = StopRule(max_steps=500, max_cost=0.05)
    run_endless_agent(rule, step_cost=0.02)
    assert rule.steps == 2
    assert rule.cost <= rule.max_cost
    assert rule.reason == "max cost reached"
    print("PASS: stopped at cost", rule.cost, "dollars")


if __name__ == "__main__":
    test_max_steps()
    test_max_cost()
    print("Stop rule OK")