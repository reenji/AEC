from dataclasses import dataclass, field


@dataclass
class Invoice:
    number: str
    customer: str
    lines: list = field(default_factory=list)   # (description, amount)

    def total(self):
        return sum(amount for _, amount in self.lines)
