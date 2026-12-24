class StopRule:
    """Decides if the agent may take one more step."""

    def __init__(self, max_steps=8, max_cost=0.05):
        self.max_steps = max_steps
        self.max_cost = max_cost  # in US dollars
        self.steps = 0
        self.cost = 0.0
        self.reason = None  # why the agent was stopped

    def allow_step(self, next_cost):
        """next_cost is the most the next step could cost."""
        if self.steps + 1 > self.max_steps:
            self.reason = "max steps reached"
            return False
        if self.cost + next_cost > self.max_cost:
            self.reason = "max cost reached"
            return False
        self.steps += 1
        return True

    def add_cost(self, real_cost):
        """Call this after each step with what it really cost."""
        self.cost += real_cost