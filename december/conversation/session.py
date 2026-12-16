from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4

@dataclass(frozen=True)
class Message:

    role: str
    content: str

    timestamp: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    def __post_init__(self):

        if self.role not in {"user", "assistant"}:
            raise ValueError("Invalid message role")

        if not self.content.strip():
            raise ValueError("Message cannot be empty")

    def to_dict(self):

        return {
            "role": self.role,
            "content": self.content
        }


class ConversationSession:

    def __init__(self):

        self.session_id = str(uuid4())

        self.created_at = datetime.now(timezone.utc)
        self.updated_at = self.created_at

        self._messages: list[Message] = []

    def add_user_message(self, content: str):

        if self.has_pending_message():
            raise RuntimeError(
                "Previous user message is awaiting a response"
            )

        self._messages.append(
            Message(
                role="user",
                content=content
            )
        )

        self._touch()

    def add_assistant_message(self, content: str):

        if not self.has_pending_message():
            raise RuntimeError(
                "No pending user message"
            )

        self._messages.append(
            Message(
                role="assistant",
                content=content
            )
        )

        self._touch()

    def has_pending_message(self):

        return bool(
            self._messages
            and self._messages[-1].role == "user"
        )

    def rollback_pending(self):

        if self.has_pending_message():

            self._messages.pop()
            self._touch()

            return True

        return False

    def get_messages(self):

        return [
            message.to_dict()
            for message in self._messages
        ]

    def get_last_user_message(self):

        for message in reversed(self._messages):

            if message.role == "user":
                return message.content

        return None

    def clear(self):

        self._messages.clear()
        self._touch()

    def reset(self):

        self.session_id = str(uuid4())

        self.created_at = datetime.now(timezone.utc)
        self.updated_at = self.created_at

        self._messages.clear()

    def message_count(self):

        return len(self._messages)

    def turn_count(self):

        return len(self._messages) // 2

    def get_statistics(self):

        duration = (
            datetime.now(timezone.utc)
            - self.created_at
        ).total_seconds()

        return {
            "session_id": self.session_id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "messages": self.message_count(),
            "completed_turns": self.turn_count(),
            "pending_response": self.has_pending_message(),
            "duration_seconds": round(duration, 2)
        }

    def _touch(self):

        self.updated_at = datetime.now(timezone.utc)