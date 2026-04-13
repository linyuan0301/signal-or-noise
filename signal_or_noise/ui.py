from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.progress import BarColumn, Progress, TextColumn
from rich import box

console = Console()


def print_banner() -> None:
    banner = Text("SIGNAL OR NOISE — 你的借口鉴定仪", style="bold white")
    console.print(Panel(banner, box=box.DOUBLE_EDGE, style="bold cyan", padding=(0, 2)))
    console.print()


def prompt_context() -> str:
    console.print("[bold yellow]你在等待什么事情？[/bold yellow]")
    console.print("[dim]（一句话背景，例如：要不要辞职创业）[/dim]")
    context = console.input("[bold]> [/bold]").strip()
    console.print()
    return context


def prompt_reasons() -> list[str]:
    console.print("[bold yellow]输入你的等待理由[/bold yellow]")
    console.print("[dim]（每行一条，输入空行结束，最多10条）[/dim]")
    reasons = []
    while len(reasons) < 10:
        line = console.input(f"[dim]{len(reasons)+1}.[/dim] ").strip()
        if not line:
            break
        reasons.append(line)
    console.print()
    return reasons


def render_results(context: str, data: dict) -> None:
    analyses = data["analyses"]
    action_index = data["action_index"]
    verdict = data["verdict"]

    # Header
    console.print(f"[bold]背景：[/bold][italic]{context}[/italic]")
    console.print()

    # Table
    table = Table(box=box.ROUNDED, show_header=True, header_style="bold magenta")
    table.add_column("理由", style="white", min_width=16)
    table.add_column("类型", min_width=8, justify="center")
    table.add_column("置信", min_width=6, justify="center")
    table.add_column("拆解", min_width=20)

    for item in analyses:
        reason = item.get("reason", "—")
        kind = item.get("type", "NOISE")
        confidence = item.get("confidence", 3)
        breakdown = item.get("breakdown", "—")

        stars = "★" * confidence + "☆" * (5 - confidence)

        if kind == "SIGNAL":
            type_text = Text("SIGNAL", style="bold green")
            stars_text = Text(stars, style="green")
        else:
            type_text = Text("NOISE", style="bold red")
            stars_text = Text(stars, style="yellow")

        table.add_row(reason, type_text, stars_text, breakdown)

    console.print(table)
    console.print()

    # Action index
    if action_index <= 30:
        level = "低 / 躺平模式"
        bar_style = "dim white"
        index_style = "bold white on grey23"
    elif action_index <= 70:
        level = "中 / 纠结模式"
        bar_style = "yellow"
        index_style = "bold yellow"
    else:
        level = "高 / 快去行动"
        bar_style = "bold green"
        index_style = "bold green"

    filled = action_index // 5
    empty = 20 - filled
    bar = "█" * filled + "░" * empty

    index_line = (
        f"[bold]行动指数：[/bold]"
        f"[{index_style}]{action_index}[/{index_style}] / 100  "
        f"[{bar_style}]{bar}[/{bar_style}]  "
        f"[bold]【{level}】[/bold]"
    )
    console.print(index_line)
    console.print()

    # Verdict panel
    verdict_text = Text(verdict, style="bold white", justify="center")
    console.print(
        Panel(
            verdict_text,
            box=box.DOUBLE_EDGE,
            style="bold red",
            padding=(0, 2),
        )
    )
    console.print()
