import argparse
import json
from datetime import datetime
from pathlib import Path

try:
    from rich.console import Console
    from rich.table import Table
except ImportError:
    Console = None
    Table = None

DATA_FILE = Path(__file__).resolve().parent / "tasks.json"

PRIORITY_STYLE = {
    "high": "[red]Ýokary[/red]",
    "medium": "[yellow]Orta[/yellow]",
    "low": "[green]Pes[/green]",
}


def load_tasks() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_tasks(tasks: list[dict]) -> None:
    DATA_FILE.write_text(
        json.dumps(tasks, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def next_id(tasks: list[dict]) -> int:
    if not tasks:
        return 1
    return max(task.get("id", 0) for task in tasks) + 1


def cmd_add(title: str, priority: str = "medium") -> None:
    tasks = load_tasks()
    task = {
        "id": next_id(tasks),
        "title": title.strip(),
        "priority": priority,
        "done": False,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    tasks.append(task)
    save_tasks(tasks)
    print(f"Goşuldy [{task['id']}] ({priority}): {task['title']}")


def cmd_list(show_all: bool = True, priority_filter: str | None = None) -> None:
    tasks = load_tasks()
    if not show_all:
        tasks = [t for t in tasks if not t.get("done")]
    if priority_filter:
        tasks = [t for t in tasks if t.get("priority", "medium") == priority_filter]

    if not tasks:
        print("Iş sanawy boş.")
        return

    if Console and Table:
        console = Console()
        table = Table(title="Todo Sanawy")
        table.add_column("ID", style="cyan", justify="right")
        table.add_column("Ýagdaýy", style="bold")
        table.add_column("Wajiblik")
        table.add_column("Işiň ady")
        table.add_column("Sene", style="dim")

        for task in tasks:
            status = "[green]✔ Edildi[/green]" if task.get("done") else "[yellow]• Garaşýar[/yellow]"
            prio = task.get("priority", "medium")
            prio_text = PRIORITY_STYLE.get(prio, prio)
            table.add_row(
                str(task["id"]),
                status,
                prio_text,
                task["title"],
                task.get("created_at", ""),
            )
        console.print(table)
    else:
        for task in tasks:
            mark = "[x]" if task.get("done") else "[ ]"
            prio = task.get("priority", "medium")
            print(f"{task['id']:>3}  {mark}  [{prio:^6}]  {task['title']}  ({task.get('created_at', '')})")


def cmd_done(task_id: int) -> None:
    tasks = load_tasks()
    for task in tasks:
        if task["id"] == task_id:
            task["done"] = True
            save_tasks(tasks)
            print(f"Tamamlandy [{task_id}]: {task['title']}")
            return
    print(f"ID={task_id} bilen iş tapylmady.")


def cmd_delete(task_id: int) -> None:
    tasks = load_tasks()
    new_tasks = [t for t in tasks if t["id"] != task_id]
    if len(new_tasks) == len(tasks):
        print(f"ID={task_id} bilen iş tapylmady.")
        return
    save_tasks(new_tasks)
    print(f"Pozuldy [{task_id}].")


def cmd_clear_done() -> None:
    tasks = load_tasks()
    remaining = [t for t in tasks if not t.get("done")]
    removed_count = len(tasks) - len(remaining)
    save_tasks(remaining)
    print(f"Edilen {removed_count} sany iş arassalandy.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Ýönekeý we amatly Python Todo CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_p = subparsers.add_parser("add", help="Täze iş goşmak")
    add_p.add_argument("title", help="Işiň ady")
    add_p.add_argument(
        "-p", "--priority",
        choices=["low", "medium", "high"],
        default="medium",
        help="Wajiblik derejesi (low, medium, high)",
    )

    list_p = subparsers.add_parser("list", help="Işleri görmek")
    list_p.add_argument("--pending", action="store_true", help="Diňe edilmedik işleri görkez")
    list_p.add_argument(
        "-p", "--priority",
        choices=["low", "medium", "high"],
        help="Diňe görkezilen wajiblikdäki işleri çykar",
    )

    done_p = subparsers.add_parser("done", help="Işi gutaryldy diýip bellemek")
    done_p.add_argument("id", type=int, help="Işiň ID-si")

    del_p = subparsers.add_parser("delete", help="Işi pozmak")
    del_p.add_argument("id", type=int, help="Işiň ID-si")

    subparsers.add_parser("clear", help="Edilen ähli işleri sanawdan arassalamak")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "add":
        cmd_add(args.title, priority=args.priority)
    elif args.command == "list":
        cmd_list(show_all=not args.pending, priority_filter=args.priority)
    elif args.command == "done":
        cmd_done(args.id)
    elif args.command == "delete":
        cmd_delete(args.id)
    elif args.command == "clear":
        cmd_clear_done()


if __name__ == "__main__":
    main()