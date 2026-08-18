from dataclasses import dataclass


@dataclass
class UsageTracker:
    input_tokens: int = 0
    output_tokens: int = 0
    input_cost_per_million: float = 0.15
    output_cost_per_million: float = 0.60

    def add_text(self, input_text: str, output_text: str) -> None:
        self.input_tokens += max(1, len(input_text) // 4)
        self.output_tokens += max(1, len(output_text) // 4)

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens

    @property
    def estimated_cost(self) -> float:
        return round(
            (
                self.input_tokens * self.input_cost_per_million
                + self.output_tokens * self.output_cost_per_million
            )
            / 1_000_000,
            6,
        )
