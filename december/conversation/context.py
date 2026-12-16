import math
from dataclasses import dataclass

class ContextBudgetError(ValueError):
    pass

@dataclass(frozen=True)
class ContextResult:

    messages: list[dict]
    estimated_tokens: int
    available_tokens: int
    original_messages: int
    dropped_messages: int

    @property
    def retained_messages(self):

        return len(self.messages)

    @property
    def remaining_tokens(self):

        return (
            self.available_tokens
            - self.estimated_tokens
        )

    @property
    def was_trimmed(self):

        return self.dropped_messages > 0


class ContextManager:

    def __init__(
        self,
        context_length: int = 4096,
        system_prompt_tokens: int = 2000,
        reserved_response_tokens: int = 800,
        safety_margin: int = 128
    ):

        if context_length <= 0:
            raise ValueError(
                "Context length must be positive"
            )

        if min(
            system_prompt_tokens,
            reserved_response_tokens,
            safety_margin
        ) < 0:
            raise ValueError(
                "Token allocations cannot be negative"
            )

        self.context_length = context_length

        self.system_prompt_tokens = (
            system_prompt_tokens
        )

        self.reserved_response_tokens = (
            reserved_response_tokens
        )

        self.safety_margin = safety_margin

        if self.available_tokens <= 0:

            raise ContextBudgetError(
                "No space available for conversation"
            )

    @property
    def available_tokens(self):

        return (
            self.context_length
            - self.system_prompt_tokens
            - self.reserved_response_tokens
            - self.safety_margin
        )

    @staticmethod
    def estimate_tokens(text: str):

        if not text:
            return 0

        byte_count = len(text.encode("utf-8"))

        return math.ceil(byte_count / 3)

    def estimate_message_tokens(self, message: dict):

        return (
            self.estimate_tokens(message["content"])
            + 8
        )

    def estimate_history_tokens(self, messages):

        return sum(
            self.estimate_message_tokens(message)
            for message in messages
        )

    @staticmethod
    def validate_history(messages):

        for index, message in enumerate(messages):

            expected_role = (
                "user" if index % 2 == 0
                else "assistant"
            )

            if message.get("role") != expected_role:

                raise ValueError(
                    "Invalid conversation message order"
                )

            content = message.get("content")

            if (
                not isinstance(content, str)
                or not content.strip()
            ):

                raise ValueError(
                    "Invalid message content"
                )

    def prepare_context(self, messages):

        self.validate_history(messages)

        original_count = len(messages)

        history = [
            message.copy()
            for message in messages
        ]

        if not history:

            return ContextResult(
                messages=[],
                estimated_tokens=0,
                available_tokens=self.available_tokens,
                original_messages=0,
                dropped_messages=0
            )

        has_pending = (
            history[-1]["role"] == "user"
        )

        protected_count = 1 if has_pending else 2

        protected_messages = history[
            -protected_count:
        ]

        protected_tokens = (
            self.estimate_history_tokens(
                protected_messages
            )
        )

        if protected_tokens > self.available_tokens:

            raise ContextBudgetError(
                "Latest conversation turn exceeds "
                "the available context budget"
            )

        total_tokens = (
            self.estimate_history_tokens(history)
        )

        start_index = 0

        while total_tokens > self.available_tokens:

            first = history[start_index]
            second = history[start_index + 1]

            total_tokens -= (
                self.estimate_message_tokens(first)
                + self.estimate_message_tokens(second)
            )

            start_index += 2

        retained = history[start_index:]

        return ContextResult(
            messages=retained,
            estimated_tokens=total_tokens,
            available_tokens=self.available_tokens,
            original_messages=original_count,
            dropped_messages=start_index
        )