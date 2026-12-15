import pytest

from december.core.router import IntelligenceRouter
from december.core.modes import IntelligenceMode


@pytest.mark.parametrize(
    "prompt, expected_mode",
    [
        ("Hi", IntelligenceMode.REFLEX),
        ("Kya haal hai?", IntelligenceMode.REFLEX),
        ("Thank you", IntelligenceMode.REFLEX),
        ("What is Python?", IntelligenceMode.REFLEX),
        ("What is binary search?", IntelligenceMode.REFLEX),
        ("Debug my Python code", IntelligenceMode.COGNITIVE),
        ("Design a secure network", IntelligenceMode.COGNITIVE),
        ("Compare TCP and UDP", IntelligenceMode.COGNITIVE),
        ("Investigate suspicious system activity",
         IntelligenceMode.COGNITIVE),
        ("", IntelligenceMode.REFLEX),
    ]
)
def test_routing(prompt, expected_mode):

    router = IntelligenceRouter()

    decision = router.route(prompt)

    assert decision.mode == expected_mode


def test_complexity_score():

    router = IntelligenceRouter()

    decision = router.route("Debug my Python code")

    assert decision.score == 3


def test_custom_threshold():

    router = IntelligenceRouter(threshold=5)

    decision = router.route("Compare TCP and UDP")

    assert decision.mode == IntelligenceMode.REFLEX