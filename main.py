from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from december.core.engine import DecemberEngine
from december.core.modes import IntelligenceMode, RoutingMode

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
        "/clear": "Clear conversation context",
        "/help": "Display available commands",
        "/exit": "Terminate session"
    }

    for command, description in commands.items():

        table.add_row(command, description)

    console.print(table)


def display_status(engine, messages):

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
        str(len(messages))
    )

    table.add_row(
        "Complexity threshold",
        str(engine.router.threshold)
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

    display_banner(engine)

    console.print(
        "[dim]Commands: /auto, /reflex, /cognitive, "
        "/route, /status, /clear, /help, /exit[/dim]\n"
    )

    messages = []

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

                display_status(engine, messages)

                continue

            if command == "/clear":

                messages.clear()

                engine.last_decision = None
                engine.last_metrics = {}

                console.print(
                    "[dim]Conversation context cleared.[/]"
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

            messages.append({
                "role": "user",
                "content": user_input
            })

            response = ""
            response_started = False

            try:

                stream = engine.generate(messages)

                for chunk in stream:

                    if not response_started:

                        display_processing_mode(engine)

                        console.print(
                            "[bold cyan]December > [/]",
                            end=""
                        )

                        response_started = True

                    response += chunk

                    console.print(
                        chunk,
                        end="",
                        markup=False,
                        highlight=False,
                        emoji=False
                    )

            except Exception as error:

                messages.pop()

                console.print(
                    "\n[red]Inference failed.[/]"
                )

                console.print(
                    str(error),
                    markup=False
                )

                continue

            if response:

                messages.append({
                    "role": "assistant",
                    "content": response
                })

            else:

                messages.pop()

                console.print(
                    "[yellow]No response received.[/]"
                )

            console.print("\n")

        except (KeyboardInterrupt, EOFError):

            console.print(
                "\n[cyan]December: Session terminated.[/]"
            )

            break


if __name__ == "__main__":
    main()