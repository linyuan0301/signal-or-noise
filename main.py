import os
import sys

from signal_or_noise import ui, analyzer


def main() -> None:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        ui.console.print(
            "[bold red]错误：[/bold red]未设置环境变量 ANTHROPIC_API_KEY"
        )
        sys.exit(1)

    ui.print_banner()

    context = ui.prompt_context()
    if not context:
        ui.console.print("[red]背景不能为空，退出。[/red]")
        sys.exit(1)

    reasons = ui.prompt_reasons()
    if not reasons:
        ui.console.print("[red]至少需要一条等待理由，退出。[/red]")
        sys.exit(1)

    ui.console.print("[dim]正在分析，请稍候…[/dim]")
    ui.console.print()

    try:
        data = analyzer.analyze(context, reasons)
    except ValueError as e:
        ui.console.print(f"[bold red]分析失败：[/bold red]{e}")
        sys.exit(1)

    ui.render_results(context, data)


if __name__ == "__main__":
    main()
