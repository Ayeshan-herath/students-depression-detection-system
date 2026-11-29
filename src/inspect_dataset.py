"""Load and summarize the student depression dataset using the standard library."""

import csv
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median


DATA_PATH = Path(__file__).resolve().parent.parent / "Student Depression Detection Dataset" / "Student_Depression_Dataset.csv"
NUMERIC_COLUMNS = {"Age", "Current_semester", "CGPA", "Cost_without_study"}
TARGET = "Depression"


def main():
    with DATA_PATH.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames
        rows = list(reader)

    print(f"Dataset: {DATA_PATH.name}\nRows: {len(rows):,}; columns: {len(columns)}")
    print(f"Exact duplicate rows: {len(rows) - len({tuple(row[c] for c in columns) for row in rows}):,}")
    print("\nColumn profiles (blank values are treated as missing):")
    for column in columns:
        values = [row[column].strip() for row in rows if row[column] and row[column].strip()]
        counts = Counter(values)
        print(f"\n{column}: {len(rows) - len(values)} missing, {len(counts)} unique")
        if column in NUMERIC_COLUMNS:
            try:
                numbers = [float(value) for value in values]
            except ValueError:
                print("  Contains non-numeric values; inspect before modeling.")
            else:
                if numbers:
                    print(f"  min={min(numbers):g}, median={median(numbers):g}, mean={mean(numbers):.2f}, max={max(numbers):g}")
        else:
            for value, count in counts.most_common():
                print(f"  {value}: {count:,} ({count / len(rows):.1%} of all rows)")

    features = [column for column in columns if column != TARGET]
    labels_by_features = defaultdict(set)
    for row in rows:
        labels_by_features[tuple(row[column] for column in features)].add(row[TARGET])
    print(f"\nFeature combinations with conflicting target labels: {sum(len(labels) > 1 for labels in labels_by_features.values())}")


if __name__ == "__main__":
    main()
