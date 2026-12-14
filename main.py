
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from december.core.engine import DecemberEngine
from december.core.modes import IntelligenceMode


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
        f"Model  : {engine.model}\n",
        style="cyan"
    )

    banner.append(
        f"Mode   : {engine.get_mode().upper()}\n",
        style="yellow"
    )

    banner.append(
        "Status : ONLINE",
        style="bold green"
    )

    console.print(
        Panel(
            banner,
            border_style="cyan",
            padding=(1, 3)
        )
    )


def display_status(engine, messages):

    table = Table(
        title="December System Status",
        border_style="cyan"
    )

    table.add_column("Property")
    table.add_column("Value")

    table.add_row("Model", engine.model)
    table.add_row("Mode", engine.get_mode().upper())
    table.add_row("Session messages", str(len(messages)))

    for key, value in engine.last_metrics.items():

        table.add_row(
            key.replace("_", " ").title(),
            str(value)
        )

    console.print(table)


def main():

    engine = DecemberEngine()

    if not engine.check_connection():

        console.print(
            "[red]December could not initialise.[/red]"
        )

        console.print(
            engine.connection_error or "Unknown error",
            markup=False
        )

        return

    display_banner(engine)

    console.print(
        "[dim]Commands: /reflex, /cognitive, "
        "/status, /clear, /help, /exit[/dim]\n"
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

            if command == "/reflex":

                engine.set_mode(
                    IntelligenceMode.REFLEX
                )

                console.print(
                    "[yellow]Reflex Mode activated.[/]"
                )

                continue

            if command == "/cognitive":

                engine.set_mode(
                    IntelligenceMode.COGNITIVE
                )

                console.print(
                    "[yellow]Cognitive Mode activated.[/]"
                )

                continue

            if command == "/clear":

                messages.clear()

                console.print(
                    "[dim]Conversation context cleared.[/]"
                )

                continue

            if command == "/status":

                display_status(engine, messages)

                continue

            if command == "/help":

                console.print(
                    "/reflex    - Fast response mode\n"
                    "/cognitive - Deep reasoning mode\n"
                    "/status    - System statistics\n"
                    "/clear     - Clear conversation\n"
                    "/help      - Show commands\n"
                    "/exit      - Terminate session"
                )

                continue

            if command.startswith("/"):

                console.print(
                    "[yellow]Unknown command. "
                    "Use /help.[/yellow]"
                )

                continue

            messages.append({
                "role": "user",
                "content": user_input
            })

            response = ""

            console.print(
                "[bold cyan]December > [/]",
                end=""
            )

            try:

                for chunk in engine.generate(messages):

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
                    "\n[red]Inference failed.[/red]"
                )

                console.print(str(error), markup=False)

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