import sys
import json
from datetime import datetime, date, timedelta
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.prompt import Prompt

console = Console()
DATA_DIR = Path(__file__).parent / "data"


def ensure_data_dir():
    DATA_DIR.mkdir(exist_ok=True)


def today_file() -> Path:
    return DATA_DIR / f"{date.today().isoformat()}.json"


def load_day(path: Path) -> list:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return []


def save_day(path: Path, records: list):
    path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")


def calc_score(mind: int, body: str) -> int:
    mind_map = {1: 100, 2: 60, 3: 30, 4: 10}
    score = mind_map[mind]
    negative = ["紧绷", "麻木", "疲惫"]
    positive = ["放松", "清醒", "暖"]
    for kw in negative:
        if kw in body:
            score -= 10
    for kw in positive:
        if kw in body:
            score += 10
    return max(0, min(100, score))


def score_color(score: int) -> str:
    if score >= 70:
        return "green"
    if score >= 40:
        return "yellow"
    return "red"


def score_bar(score: int) -> str:
    filled = round(score / 10)
    return "●" * filled + "○" * (10 - filled)


def status_line(score: int) -> str:
    if score >= 70:
        return "你在这里。"
    if score >= 40:
        return "还在，但有点飘。"
    return "去找找自己在哪。"


def cmd_check():
    ensure_data_dir()

    console.print()
    console.rule("[dim]presence check-in[/dim]")
    console.print()

    doing = Prompt.ask("[bold]你现在在做什么？[/bold]")
    body = Prompt.ask(
        "[bold]身体有什么感觉？[/bold]",
        default="",
        show_default=False,
    )
    console.print("[dim]脑子跟上了吗？  1=完全在线  2=一半一半  3=飘走了  4=空白[/dim]")
    while True:
        mind_raw = Prompt.ask("[bold]选择 1–4[/bold]")
        if mind_raw in ("1", "2", "3", "4"):
            mind = int(mind_raw)
            break
        console.print("[red]请输入 1、2、3 或 4[/red]")

    score = calc_score(mind, body)
    now = datetime.now().strftime("%H:%M")

    record = {"time": now, "doing": doing, "body": body, "mind": mind, "score": score}
    path = today_file()
    records = load_day(path)
    records.append(record)
    save_day(path, records)

    color = score_color(score)
    score_text = Text(str(score), style=f"bold {color}")
    panel_content = Text()
    panel_content.append("在场指数  ", style="dim")
    panel_content.append(str(score), style=f"bold {color} u")
    panel_content.append("\n\n")
    panel_content.append(status_line(score), style=color)

    console.print()
    console.print(Panel(panel_content, title=f"[dim]{now}[/dim]", expand=False, padding=(1, 4)))
    console.print()


def cmd_today():
    ensure_data_dir()
    records = load_day(today_file())

    console.print()
    console.rule("[bold]今天的在场记录[/bold]")
    console.print()

    if not records:
        console.print("  [dim]今天还没有 check-in 记录。[/dim]")
        console.print()
        console.rule()
        console.print()
        return

    for r in records:
        bar = score_bar(r["score"])
        color = score_color(r["score"])
        line = Text()
        line.append(f"  {r['time']}  ", style="dim")
        line.append(f"[{bar}]", style=color)
        line.append(f"  {r['score']:>3}   ", style=f"bold {color}")
        line.append(f"{r['doing']:<14}", style="white")
        line.append(f"  身体：{r['body']}", style="dim")
        console.print(line)

    console.print()

    scores = [r["score"] for r in records]
    avg = round(sum(scores) / len(scores))
    best = max(records, key=lambda r: r["score"])
    avg_color = score_color(avg)
    avg_indicator = "🟢" if avg >= 70 else "🟡" if avg >= 40 else "🔴"

    console.print(f"  今日平均在场指数：[bold {avg_color}]{avg}[/bold {avg_color}]  {avg_indicator}")
    console.print(f"  check-in 次数：{len(records)}")
    console.print(f"  最在场的时刻：{best['time']}（{best['score']}分）")
    console.print()
    console.rule()
    console.print()


def cmd_history():
    ensure_data_dir()

    today = date.today()
    rows = []
    for i in range(7):
        d = today - timedelta(days=i)
        path = DATA_DIR / f"{d.isoformat()}.json"
        records = load_day(path)
        if not records:
            continue
        scores = [r["score"] for r in records]
        rows.append({
            "date": d.isoformat(),
            "count": len(records),
            "avg": round(sum(scores) / len(scores)),
            "high": max(scores),
            "low": min(scores),
        })

    console.print()
    if not rows:
        console.print("[dim]最近7天暂无记录。[/dim]")
        console.print()
        return

    table = Table(title="最近7天在场记录", show_lines=False, header_style="bold dim")
    table.add_column("日期", style="dim")
    table.add_column("次数", justify="center")
    table.add_column("平均分", justify="center")
    table.add_column("最高", justify="center")
    table.add_column("最低", justify="center")

    for row in rows:
        color = score_color(row["avg"])
        table.add_row(
            row["date"],
            str(row["count"]),
            f"[bold {color}]{row['avg']}[/bold {color}]",
            f"[green]{row['high']}[/green]",
            f"[red]{row['low']}[/red]",
        )

    console.print(table)
    console.print()


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "check":
        cmd_check()
    elif cmd == "today":
        cmd_today()
    elif cmd == "history":
        cmd_history()
    else:
        console.print(f"[red]未知命令：{cmd}[/red]  用法：check / today / history")
        sys.exit(1)


if __name__ == "__main__":
    main()
