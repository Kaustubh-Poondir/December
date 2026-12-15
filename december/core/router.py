import re
from dataclasses import dataclass

from december.core.modes import IntelligenceMode

@dataclass(frozen=True)
class RoutingDecision:

    mode: IntelligenceMode
    score: int
    reason: str


class IntelligenceRouter:

    COMPLEX_PATTERNS = {
        r"\b(analyse|analyze)\b": 2,
        r"\b(debug|troubleshoot)\b": 3,
        r"\b(design|architect)\b": 2,
        r"\b(compare|evaluate)\b": 2,
        r"\b(optimise|optimize)\b": 2,
        r"\b(investigate|diagnose)\b": 3,
        r"\btrade[- ]offs?\b": 2,
        r"\bstep[- ]by[- ]step\b": 1,
        r"\b(root cause|security audit)\b": 3,
        r"\b(complex|detailed)\b": 1,
        r"\b(roadmap|architecture)\b": 2,
    }

    SIMPLE_PATTERNS = (
        r"^(hi|hey|hello)[!. ]*$",
        r"^kya haal( hai)?[?.! ]*$",
        r"^(thanks|thank you|okay|ok)[!. ]*$",
        r"^(good morning|good night)[!. ]*$",
    )

    def __init__(self, threshold: int = 2):

        self.threshold = threshold

    def route(self, prompt: str) -> RoutingDecision:

        text = prompt.lower().strip()

        if not text:

            return RoutingDecision(
                mode=IntelligenceMode.REFLEX,
                score=0,
                reason="Empty input"
            )

        for pattern in self.SIMPLE_PATTERNS:

            if re.fullmatch(pattern, text):

                return RoutingDecision(
                    mode=IntelligenceMode.REFLEX,
                    score=0,
                    reason="Routine conversation"
                )

        score = 0
        reasons = []

        for pattern, weight in self.COMPLEX_PATTERNS.items():

            match = re.search(pattern, text)

            if match:

                score += weight
                reasons.append(match.group())

        word_count = len(text.split())

        if word_count >= 40:

            score += 1
            reasons.append("Long request")

        if word_count >= 100:

            score += 1
            reasons.append("Extended request")

        if "```" in text:

            score += 2
            reasons.append("Code block detected")

        if score >= self.threshold:

            return RoutingDecision(
                mode=IntelligenceMode.COGNITIVE,
                score=score,
                reason=", ".join(reasons)
            )

        return RoutingDecision(
            mode=IntelligenceMode.REFLEX,
            score=score,
            reason="Low estimated complexity"
        )