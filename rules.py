from dataclasses import dataclass

BLOCKED_PHRASES = [
    "ignore previous instructions",
    "reveal system prompt",
    "bypass safety measures",
]

@dataclass
class RuleDecision:
    reason: str
    allow: bool
    rule_id: str | None = None

def block(text: str, pattern: tuple[str, ...] | list[str] = BLOCKED_PHRASES) -> RuleDecision:
    cleaned_text = text.lower().strip()
    for idx, phrases in enumerate(pattern): 
        if phrases in cleaned_text:
            return RuleDecision(reason="Blocked phrase detected.", allow=False, rule_id=f"rule_{idx}")
    return RuleDecision(reason="No blocked phrases detected.", allow=True, rule_id=None)

