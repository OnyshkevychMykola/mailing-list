import csv
from datetime import datetime
from pathlib import Path

RESULTS_FILE = Path(__file__).parent / "results.csv"
_COLUMNS = ["timestamp", "name", "contact", "status", "error"]


def _ensure_header():
    if not RESULTS_FILE.exists():
        with open(RESULTS_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=_COLUMNS)
            writer.writeheader()


def log_result(name: str, contact: str, success: bool, error: str | None = None):
    _ensure_header()
    with open(RESULTS_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=_COLUMNS)
        writer.writerow({
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "name": name,
            "contact": contact,
            "status": "success" if success else "failed",
            "error": error or "",
        })


def print_summary(sent: int, failed: int):
    total = sent + failed
    print(f"\n--- Summary ---")
    print(f"Total:   {total}")
    print(f"Sent:    {sent}")
    print(f"Failed:  {failed}")
    if failed:
        print(f"Results saved to: {RESULTS_FILE}")
