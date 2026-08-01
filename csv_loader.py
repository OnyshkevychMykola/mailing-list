import csv
from dataclasses import dataclass
from pathlib import Path


REQUIRED_COLUMNS = {"name", "contact"}


@dataclass
class Recipient:
    name: str
    contact: str


def load_recipients(csv_path: str) -> list[Recipient]:
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    recipients: list[Recipient] = []

    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"CSV missing required columns: {missing}")

        for i, row in enumerate(reader, start=2):
            name = row["name"].strip()
            contact = row["contact"].strip()

            if not name or not contact:
                print(f"[WARNING] Row {i}: skipping — empty name or contact.")
                continue

            recipients.append(Recipient(name=name, contact=contact))

    return recipients
