"""Report rows, missing values and duplicate rows for each CSV in data/."""
import csv
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def summarize(path):
    rows = missing = duplicates = 0
    seen = set()
    with path.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.reader(file)
        next(reader, None)  # skip header
        for row in reader:
            rows += 1
            missing += sum(1 for value in row if not value.strip())
            key = tuple(row)
            if key in seen:
                duplicates += 1
            seen.add(key)
    return rows, missing, duplicates


def main():
    files = sorted(DATA_DIR.rglob("*.csv"))
    if not files:
        print("No CSV files found. Generate the data first.")
    for path in files:
        rows, missing, duplicates = summarize(path)
        print(f"{path.relative_to(DATA_DIR)}: rows={rows}, "
              f"missing={missing}, duplicates={duplicates}")


if __name__ == "__main__":
    main()
