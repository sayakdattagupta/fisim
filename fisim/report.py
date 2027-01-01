import sys
import os
import csv
import subprocess


def sort_key(item):
    elf_path, addr = item[0]
    if addr:
        try:
            num_addr = int(addr, 0)
        except ValueError:
            num_addr = 0
    else:
        num_addr = 0
    return (elf_path, num_addr, addr)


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
    if line_part:
        line_num = line_part.split()[0]
    else:
        line_num = "?"
    return func, line_num


def format_pin(PIN):
    pin_names = {
        "11223344": "all bytes wrong",
        "deadbe00": "last byte wrong",
    }
    return pin_names.get(PIN, PIN)


def format_campaign(csv_path, elf_path, PIN):
    filename = os.path.basename(csv_path)
    stem = os.path.splitext(filename)[0].lower()
    if "skip" in stem:
        model = "Skip"
    elif "flip" in stem:
        model = "Flip"
    else:
        model = filename

    elf_name = os.path.splitext(os.path.basename(elf_path))[0]
    if "_" in elf_name:
        opt = elf_name.split("_")[-1]
    else:
        opt = elf_name
    if opt.startswith("O"):
        opt = "-" + opt

    return f"{model}, {opt}, {format_pin(PIN)}"


def read_csv(path, campaigns, show_bypasses=False):
    bypass_counts = {}

    with open(path, mode="r", newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            elf_path = row["ELF"]
            PIN = row["PIN"]
            label = row["label"]

            key = (path, elf_path, PIN)
            if key not in campaigns:
                campaigns[key] = {}
            campaigns[key][label] = campaigns[key].get(label, 0) + 1

            if label == "bypass":
                bkey = (elf_path, row["address"])
                bypass_counts[bkey] = bypass_counts.get(bkey, 0) + 1

    if show_bypasses:
        print(f"=== {path} ===")
        for (elf_path, address), count in sorted(bypass_counts.items(), key=sort_key):
            func, line_num = addr_to_line(elf_path, address)
            print(f"{elf_path} | {address} | {func}:{line_num} | {count}")
        print()


def get_summary(csv_paths, show_bypasses=False):
    labels = [
        "bypass",
        "counter",
        "crash",
        "hang",
        "no effect",
    ]
    campaigns = {}

    for path in csv_paths:
        read_csv(path, campaigns, show_bypasses=show_bypasses)

    rows = []
    for (path, elf_path, PIN), counts in sorted(campaigns.items()):
        total = sum(counts.values())
        pcts = {}
        for lbl in labels:
            if total:
                pcts[lbl] = counts.get(lbl, 0) / total * 100
            else:
                pcts[lbl] = 0.0

        rows.append(
            {
                "campaign": format_campaign(path, elf_path, PIN),
                "counts": counts,
                "pcts": pcts,
                "total": total,
            }
        )

    return rows


def print_summary(rows):
    labels = [
        "bypass",
        "counter",
        "crash",
        "hang",
        "no effect",
    ]

    header = ["Campaign"] + labels + ["Total", "Bypass %"]
    print("\t".join(header))

    for item in rows:
        counts = item["counts"]
        row = [item["campaign"]]
        for lbl in labels:
            row.append(str(counts.get(lbl, 0)))
        row.append(str(item["total"]))
        row.append(f"{item['pcts']['bypass']:.1f}")
        print("\t".join(row))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: python {sys.argv[0]} <csv_path> [csv_path2 ...]")
        sys.exit(1)

    rows = get_summary(sys.argv[1:], show_bypasses=True)
    print_summary(rows)
