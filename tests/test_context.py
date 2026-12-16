import pytest

from december.conversation.context import (
    ContextManager,
    ContextBudgetError
)

def make_manager(budget=100):

    return ContextManager(
        context_length=budget,
        system_prompt_tokens=0,
        reserved_response_tokens=0,
        safety_margin=0
    )

def test_default_budget():

    manager = ContextManager()

    assert manager.available_tokens == 1168


def test_invalid_context_length():

    with pytest.raises(ValueError):

        ContextManager(context_length=0)


def test_negative_allocation():

    with pytest.raises(ValueError):

        ContextManager(safety_margin=-1)


def test_insufficient_budget():

    with pytest.raises(ContextBudgetError):

        ContextManager(
            context_length=100,
            system_prompt_tokens=200
        )


def test_empty_token_estimate():

    assert ContextManager.estimate_tokens("") == 0


def test_token_estimation():

    assert (
        ContextManager.estimate_tokens("abcdef")
        == 2
    )


def test_unicode_token_estimation():

    text = "\u0928\u092e\u0938\u094d\u0924\u0947"

    assert (
        ContextManager.estimate_tokens(text)
        == 6
    )


def test_message_overhead():

    manager = make_manager()

    message = {
        "role": "user",
        "content": "abc"
    }

    assert (
        manager.estimate_message_tokens(message)
        == 9
    )


def test_empty_history():

    manager = make_manager()

    result = manager.prepare_context([])

    assert result.messages == []
    assert result.estimated_tokens == 0
    assert result.dropped_messages == 0


def test_history_within_budget():

    manager = make_manager()

    history = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hey"}
    ]

    result = manager.prepare_context(history)

    assert result.messages == history
    assert not result.was_trimmed


def test_trim_oldest_complete_turn():

    manager = make_manager()

    history = [
        {"role": "user", "content": "A" * 150},
        {"role": "assistant", "content": "B" * 150},
        {"role": "user", "content": "Hello"}
    ]

    result = manager.prepare_context(history)

    assert result.messages == history[-1:]
    assert result.dropped_messages == 2
    assert result.was_trimmed


def test_preserve_latest_complete_turn():

    manager = make_manager()

    history = [
        {"role": "user", "content": "A" * 150},
        {"role": "assistant", "content": "B" * 150},
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hey"}
    ]

    result = manager.prepare_context(history)

    assert result.messages == history[-2:]
    assert result.dropped_messages == 2


def test_original_history_unchanged():

    manager = make_manager()

    history = [
        {"role": "user", "content": "A" * 150},
        {"role": "assistant", "content": "B" * 150},
        {"role": "user", "content": "Hello"}
    ]

    manager.prepare_context(history)

    assert len(history) == 3


def test_context_copy_isolation():

    manager = make_manager()

    history = [
        {"role": "user", "content": "Original"}
    ]

    result = manager.prepare_context(history)

    result.messages[0]["content"] = "Modified"

    assert history[0]["content"] == "Original"


def test_oversized_latest_request():

    manager = make_manager()

    history = [
        {"role": "user", "content": "A" * 500}
    ]

    with pytest.raises(ContextBudgetError):

        manager.prepare_context(history)


def test_invalid_message_order():

    manager = make_manager()

    history = [
        {"role": "assistant", "content": "Hello"}
    ]

    with pytest.raises(ValueError):

        manager.prepare_context(history)


def test_empty_message_content():

    manager = make_manager()

    history = [
        {"role": "user", "content": "   "}
    ]

    with pytest.raises(ValueError):

        manager.prepare_context(history)


def test_context_statistics():

    manager = make_manager()

    history = [
        {"role": "user", "content": "abc"}
    ]

    result = manager.prepare_context(history)

    assert result.original_messages == 1
    assert result.retained_messages == 1
    assert result.estimated_tokens == 9
    assert result.remaining_tokens == 91


def test_multiple_turns_trimmed():

    manager = make_manager()

    history = [
        {"role": "user", "content": "A" * 150},
        {"role": "assistant", "content": "B" * 150},
        {"role": "user", "content": "C" * 150},
        {"role": "assistant", "content": "D" * 150},
        {"role": "user", "content": "Latest"}
    ]

    result = manager.prepare_context(history)

    assert result.dropped_messages == 4
    assert result.messages == history[-1:]


def test_exact_budget_boundary():

    manager = make_manager(budget=10)

    history = [
        {"role": "user", "content": "abcdef"}
    ]

    result = manager.prepare_context(history)

    assert result.estimated_tokens == 10
    assert result.remaining_tokens == 0
    assert not result.was_trimmed