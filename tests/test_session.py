import pytest

from december.conversation.session import (
    ConversationSession,
    Message
)


def test_new_session():

    session = ConversationSession()

    assert session.message_count() == 0
    assert session.turn_count() == 0
    assert not session.has_pending_message()


def test_unique_session_ids():

    first = ConversationSession()
    second = ConversationSession()

    assert first.session_id != second.session_id


def test_add_user_message():

    session = ConversationSession()

    session.add_user_message("Hello December")

    assert session.message_count() == 1
    assert session.has_pending_message()


def test_complete_conversation_turn():

    session = ConversationSession()

    session.add_user_message("Hello")
    session.add_assistant_message("Hey")

    assert session.message_count() == 2
    assert session.turn_count() == 1
    assert not session.has_pending_message()


def test_message_format():

    session = ConversationSession()

    session.add_user_message("Hello")

    assert session.get_messages() == [
        {
            "role": "user",
            "content": "Hello"
        }
    ]


def test_duplicate_pending_message():

    session = ConversationSession()

    session.add_user_message("First request")

    with pytest.raises(RuntimeError):

        session.add_user_message("Second request")


def test_orphan_assistant_message():

    session = ConversationSession()

    with pytest.raises(RuntimeError):

        session.add_assistant_message("Unexpected response")


def test_rollback_pending():

    session = ConversationSession()

    session.add_user_message("First")
    session.add_assistant_message("Response")

    session.add_user_message("Failed request")

    assert session.rollback_pending()
    assert session.message_count() == 2
    assert session.turn_count() == 1
    assert not session.has_pending_message()


def test_rollback_without_pending_message():

    session = ConversationSession()

    assert session.rollback_pending() is False


def test_last_user_message():

    session = ConversationSession()

    session.add_user_message("Python")
    session.add_assistant_message("Understood")

    session.add_user_message("What did I say?")

    assert (
        session.get_last_user_message()
        == "What did I say?"
    )


def test_clear_session():

    session = ConversationSession()

    original_id = session.session_id

    session.add_user_message("Hello")
    session.add_assistant_message("Hey")

    session.clear()

    assert session.message_count() == 0
    assert session.session_id == original_id


def test_reset_session():

    session = ConversationSession()

    original_id = session.session_id

    session.add_user_message("Hello")

    session.reset()

    assert session.message_count() == 0
    assert session.session_id != original_id


def test_invalid_role():

    with pytest.raises(ValueError):

        Message(
            role="invalid",
            content="Hello"
        )


def test_empty_message():

    with pytest.raises(ValueError):

        Message(
            role="user",
            content="   "
        )


def test_history_isolation():

    session = ConversationSession()

    session.add_user_message("Original message")

    history = session.get_messages()

    history[0]["content"] = "Modified message"

    assert (
        session.get_last_user_message()
        == "Original message"
    )


def test_session_statistics():

    session = ConversationSession()

    session.add_user_message("Hello")
    session.add_assistant_message("Hey")

    stats = session.get_statistics()

    assert stats["messages"] == 2
    assert stats["completed_turns"] == 1
    assert stats["pending_response"] is False
    assert stats["duration_seconds"] >= 0