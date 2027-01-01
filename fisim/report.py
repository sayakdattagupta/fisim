import sys
import csv
from collections import Counter


def sort_key(item):
    (elf, addr), _ = item
    try:
        numeric_addr = int(addr, 0) if addr else 0
    except ValueError:
        numeric_addr = 0
    return (elf, numeric_addr, addr)


def generate_report(csv_paths):
    for path in csv_paths:
        counts = Counter()

        with open(path, mode="r", newline="", encoding="utf-8") as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                if row["label"] == "bypass":
                    key = (row["ELF"], row["address"])
                    counts[key] += 1

        print(f"=== {path} ===")
        for (elf, address), count in sorted(counts.items(), key=sort_key):
            print(f"{elf} | {address} | {count}")
        print()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: python {sys.argv[0]} <csv_path> [csv_path2 ...]")
        sys.exit(1)

    generate_report(sys.argv[1:])
