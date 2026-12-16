from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from december.core.engine import DecemberEngine
from december.core.modes import IntelligenceMode, RoutingMode

from december.conversation.session import ConversationSession
from december.conversation.context import ContextBudgetError


console = Console()


def display_banner(engine):

    assistant = engine.config.assistant

    banner = Text()

    banner.append(
        "D E C E M B E R\n",
        style="bold cyan"
    )

    banner.append(
        "Personal Cognitive Intelligence System\n",
        style="white"
    )

    banner.append(
        f"v{assistant['version']} "
        f"{assistant['codename'].upper()}\n\n",
        style="dim"
    )

    banner.append(
        f"Model   : {engine.model}\n",
        style="cyan"
    )

    banner.append(
        f"Routing : {engine.get_routing_mode().upper()}\n",
        style="magenta"
    )

    banner.append(
        f"Mode    : {engine.get_mode().upper()}\n",
        style="yellow"
    )

    context_status = (
        "ENABLED" if engine.context_enabled
        else "DISABLED"
    )

    banner.append(
        f"Context : {context_status}\n",
        style="cyan"
    )

    banner.append(
        "Status  : ONLINE",
        style="bold green"
    )

    console.print(
        Panel(
            banner,
            border_style="cyan",
            padding=(1, 3)
        )
    )


def display_help():

    table = Table(
        title="December Command Registry",
        border_style="cyan"
    )

    table.add_column("Command", style="cyan")
    table.add_column("Description")

    commands = {
        "/auto": "Automatic intelligence selection",
        "/reflex": "Force fast response mode",
        "/cognitive": "Force deep reasoning mode",
        "/route": "Inspect last routing decision",
        "/status": "Display system statistics",
        "/session": "Display session statistics",
        "/context": "Display context diagnostics",
        "/clear": "Clear current conversation",
        "/new": "Start a new conversation session",
        "/help": "Display available commands",
        "/exit": "Terminate session"
    }

    for command, description in commands.items():

        table.add_row(command, description)

    console.print(table)


def display_status(engine, session):

    table = Table(
        title="December System Status",
        border_style="cyan"
    )

    table.add_column("Property")
    table.add_column("Value", style="cyan")

    table.add_row("Model", engine.model)

    table.add_row(
        "Routing policy",
        engine.get_routing_mode().upper()
    )

    table.add_row(
        "Current mode",
        engine.get_mode().upper()
    )

    table.add_row(
        "Session messages",
        str(session.message_count())
    )

    table.add_row(
        "Completed turns",
        str(session.turn_count())
    )

    table.add_row(
        "Complexity threshold",
        str(engine.router.threshold)
    )

    table.add_row(
        "Context management",
        "Enabled" if engine.context_enabled
        else "Disabled"
    )

    for key, value in engine.last_metrics.items():

        table.add_row(
            "Last " + key.replace("_", " "),
            str(value)
        )

    console.print(table)


def display_routing_decision(engine):

    decision = engine.last_decision

    if decision is None:

        console.print(
            "[dim]No routing decisions recorded yet.[/]"
        )

        return

    table = Table(
        title="Last Routing Decision",
        border_style="magenta"
    )

    table.add_column("Property")
    table.add_column("Value")

    table.add_row(
        "Selected mode",
        decision.mode.value.upper()
    )

    table.add_row(
        "Complexity score",
        str(decision.score)
    )

    table.add_row(
        "Threshold",
        str(engine.router.threshold)
    )

    table.add_row(
        "Reason",
        decision.reason
    )

    console.print(table)


def display_session(session):

    statistics = session.get_statistics()

    table = Table(
        title="Conversation Session",
        border_style="cyan"
    )

    table.add_column("Property")
    table.add_column("Value", style="cyan")

    for key, value in statistics.items():

        table.add_row(
            key.replace("_", " ").title(),
            str(value)
        )

    console.print(table)


def display_context(engine):

    statistics = engine.get_context_statistics()

    table = Table(
        title="Context Diagnostics - Last Request",
        border_style="cyan"
    )

    table.add_column("Property")
    table.add_column("Value")

    for key, value in statistics.items():

        table.add_row(
            key.replace("_", " ").title(),
            str(value)
        )

    console.print(table)

    if not statistics.get("prepared"):

        console.print(
            "[dim]No context has been prepared yet.[/]"
        )

        return

    available = statistics["available_tokens"]
    used = statistics["estimated_tokens"]

    utilisation = (
        used / available * 100
        if available > 0
        else 0
    )

    console.print(
        f"Estimated context utilisation: "
        f"{utilisation:.1f}%"
    )

    if statistics["was_trimmed"]:

        console.print(
            "[yellow]Older messages were excluded "
            "from the last inference request.[/]"
        )

        console.print(
            "[dim]Full conversation history "
            "remains in the session.[/]"
        )


def display_processing_mode(engine):

    mode = engine.get_mode()

    if mode == "cognitive":

        console.print(
            "[dim magenta]Processing: COGNITIVE[/]"
        )

    else:

        console.print(
            "[dim yellow]Processing: REFLEX[/]"
        )


def main():

    engine = DecemberEngine()

    if not engine.check_connection():

        console.print(
            "[red]December could not initialise.[/]"
        )

        console.print(
            engine.connection_error or "Unknown error",
            markup=False
        )

        return

    session = ConversationSession()

    display_banner(engine)

    console.print(
        "[dim]Commands: /auto, /reflex, /cognitive, "
        "/route, /status, /session, /context, "
        "/clear, /new, /help, /exit[/dim]\n"
    )

    while True:

        try:

            user_input = console.input(
                "[bold green]You > [/]"
            ).strip()

            if not user_input:
                continue

            command = user_input.lower()

            if command in {"/exit", "exit", "/quit"}:

                console.print(
                    "[cyan]December: Session terminated.[/]"
                )

                break

            if command == "/auto":

                engine.set_routing_mode(
                    RoutingMode.AUTO
                )

                console.print(
                    "[magenta]Adaptive Intelligence activated.[/]"
                )

                continue

            if command == "/reflex":

                engine.set_mode(
                    IntelligenceMode.REFLEX
                )

                console.print(
                    "[yellow]Reflex Mode locked.[/]"
                )

                continue

            if command == "/cognitive":

                engine.set_mode(
                    IntelligenceMode.COGNITIVE
                )

                console.print(
                    "[magenta]Cognitive Mode locked.[/]"
                )

                continue

            if command == "/route":

                display_routing_decision(engine)

                continue

            if command == "/status":

                display_status(engine, session)

                continue

            if command == "/session":

                display_session(session)

                continue

            if command == "/context":

                display_context(engine)

                continue

            if command == "/clear":

                session.clear()
                engine.clear_diagnostics()

                console.print(
                    "[dim]Conversation context cleared.[/]"
                )

                continue

            if command == "/new":

                session.reset()
                engine.clear_diagnostics()

                console.print(
                    "[cyan]New conversation session created.[/]"
                )

                continue

            if command == "/help":

                display_help()

                continue

            if command.startswith("/"):

                console.print(
                    "[yellow]Unknown command. Use /help.[/]"
                )

                continue

            response_parts = []
            response_started = False

            try:

                session.add_user_message(user_input)

                stream = engine.generate(
                    session.get_messages()
                )

                for chunk in stream:

                    if not response_started:

                        display_processing_mode(engine)

                        console.print(
                            "[bold cyan]December > [/]",
                            end=""
                        )

                        response_started = True

                    response_parts.append(chunk)

                    console.print(
                        chunk,
                        end="",
                        markup=False,
                        highlight=False,
                        emoji=False
                    )

                response = "".join(response_parts)

                if response.strip():

                    session.add_assistant_message(
                        response
                    )

                else:

                    session.rollback_pending()

                    console.print(
                        "\n[yellow]No visible response received.[/]"
                    )

                if (
                    engine.last_metrics.get(
                        "completion_reason"
                    ) == "length"
                ):

                    console.print(
                        "\n[yellow]Generation limit reached. "
                        "The response may be incomplete.[/]"
                    )

                console.print()

            except ContextBudgetError as error:

                session.rollback_pending()

                console.print(
                    "\n[yellow]Request exceeds the "
                    "available context budget.[/]"
                )

                console.print(str(error), markup=False)

                console.print(
                    "[dim]Try a shorter request or "
                    "split it into smaller parts.[/]\n"
                )

            except Exception as error:

                session.rollback_pending()

                console.print(
                    "\n[red]Inference failed.[/]"
                )

                console.print(
                    str(error),
                    markup=False
                )

                console.print()

        except (KeyboardInterrupt, EOFError):

            session.rollback_pending()

            console.print(
                "\n[cyan]December: Session terminated.[/]"
            )

            break


if __name__ == "__main__":
    main()