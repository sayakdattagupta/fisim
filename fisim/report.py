import sys
import os
import csv
import subprocess
from collections import Counter, defaultdict


LABELS = ["bypass", "counter", "crash", "hang", "no effect"]


def sort_key(item):
    (elf, addr), _ = item
    try:
        numeric_addr = int(addr, 0) if addr else 0
    except ValueError:
        numeric_addr = 0
    return (elf, numeric_addr, addr)


def addr_to_line(elf_path, address):
    res = subprocess.run(
        ["arm-none-eabi-addr2line", "-f", "-e", elf_path, address],
        capture_output=True,
        text=True,
    )
    lines = res.stdout.strip().splitlines()
    if len(lines) < 2:
        return "?", "?"

    func = lines[0].strip()
    loc = lines[1].strip()
    line_part = loc.rsplit(":", 1)[-1]
    line_num = line_part.split()[0] if line_part else "?"
    return func, line_num


def format_campaign(csv_path, elf_path, pin):
    stem = os.path.splitext(os.path.basename(csv_path))[0].lower()
    if "skip" in stem:
        model = "Skip"
    elif "flip" in stem:
        model = "Flip"
    else:
        model = os.path.basename(csv_path)

    elf_name = os.path.splitext(os.path.basename(elf_path))[0]
    opt = elf_name.split("_")[-1] if "_" in elf_name else elf_name
    return f"{model}, {opt}, {pin}"


def generate_report(csv_paths):
    campaigns = defaultdict(Counter)

    for path in csv_paths:
        bypass_counts = Counter()

        with open(path, mode="r", newline="", encoding="utf-8") as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                campaigns[(path, row["ELF"], row["PIN"])][row["label"]] += 1
                if row["label"] == "bypass":
                    bypass_counts[(row["ELF"], row["address"])] += 1

        print(f"=== {path} ===")
        for (elf, address), count in sorted(bypass_counts.items(), key=sort_key):
            func, line_num = addr_to_line(elf, address)
            print(f"{elf} | {address} | {func}:{line_num} | {count}")
        print()

    header = ["Campaign"] + LABELS + ["Total", "Bypass %"]
    print("\t".join(header))

    for (path, elf, pin), label_counts in sorted(campaigns.items()):
        total = sum(label_counts.values())
        bypass_pct = (label_counts["bypass"] / total * 100) if total else 0.0
        name = format_campaign(path, elf, pin)
        row = (
            [name]
            + [str(label_counts[lbl]) for lbl in LABELS]
            + [str(total), f"{bypass_pct:.1f}"]
        )
        print("\t".join(row))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: python {sys.argv[0]} <csv_path> [csv_path2 ...]")
        sys.exit(1)

    generate_report(sys.argv[1:])
