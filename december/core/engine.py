from time import perf_counter

from ollama import Client

from december.core.config import Config
from december.core.modes import IntelligenceMode, RoutingMode
from december.core.router import IntelligenceRouter, RoutingDecision

class DecemberEngine:

    def __init__(self):

        self.config = Config()

        self.client = Client(
            host=self.config.ollama["host"]
        )

        self.model = self.config.ollama["model"]

        self.mode = IntelligenceMode(
            self.config.intelligence["default_mode"]
        )

        routing_config = self.config.intelligence["routing"]

        self.routing_mode = RoutingMode(
            routing_config["default_policy"]
        )

        self.router = IntelligenceRouter(
            threshold=routing_config["complexity_threshold"]
        )

        self.last_decision = None
        self.last_metrics = {}
        self.connection_error = None

    def check_connection(self):

        try:
            self.client.show(self.model)
            self.connection_error = None
            return True

        except Exception as error:
            self.connection_error = str(error)
            return False

    def set_mode(self, mode: IntelligenceMode):

        self.mode = IntelligenceMode(mode)

        self.routing_mode = RoutingMode(
            self.mode.value
        )

    def set_routing_mode(self, mode: RoutingMode):

        self.routing_mode = RoutingMode(mode)

        if self.routing_mode != RoutingMode.AUTO:

            self.mode = IntelligenceMode(
                self.routing_mode.value
            )

    def get_mode(self):

        return self.mode.value

    def get_routing_mode(self):

        return self.routing_mode.value

    def resolve_mode(self, prompt: str):

        if self.routing_mode == RoutingMode.AUTO:

            decision = self.router.route(prompt)

        else:

            decision = RoutingDecision(
                mode=IntelligenceMode(
                    self.routing_mode.value
                ),
                score=0,
                reason="Manual mode override"
            )

        self.mode = decision.mode
        self.last_decision = decision

        return decision

    def generate(self, messages):

        self.last_metrics = {}

        latest_prompt = next(
            (
                message["content"]
                for message in reversed(messages)
                if message["role"] == "user"
            ),
            ""
        )

        decision = self.resolve_mode(latest_prompt)

        mode_config = self.config.intelligence[
            decision.mode.value
        ]

        start_time = perf_counter()
        first_token_time = None

        stream = self.client.chat(
            model=self.model,
            messages=messages,
            stream=True,
            think=mode_config["think"],
            keep_alive=self.config.ollama["keep_alive"],
            options={
                "num_ctx": self.config.ollama[
                    "context_length"
                ],
                "temperature": mode_config["temperature"],
                "top_p": mode_config["top_p"],
                "top_k": mode_config["top_k"]
            }
        )

        for chunk in stream:

            content = chunk.message.content or ""

            if content:

                if first_token_time is None:

                    first_token_time = (
                        perf_counter() - start_time
                    )

                yield content

            if chunk.done:

                eval_count = chunk.eval_count or 0
                eval_duration = chunk.eval_duration or 0

                speed = (
                    eval_count / (eval_duration / 1e9)
                    if eval_duration > 0
                    else 0
                )

                self.last_metrics = {
                    "routing_policy": self.get_routing_mode(),
                    "mode": self.get_mode(),
                    "complexity_score": decision.score,
                    "routing_reason": decision.reason,
                    "generated_tokens": eval_count,
                    "prompt_tokens": (
                        chunk.prompt_eval_count or 0
                    ),
                    "tokens_per_second": round(speed, 2),
                    "first_response_seconds": (
                        round(first_token_time, 2)
                        if first_token_time is not None
                        else None
                    ),
                    "total_seconds": round(
                        (chunk.total_duration or 0) / 1e9,
                        2
                    )
                }