import sys
import csv
from fisim.emu import create_m33_emu, load_firmware, run_verify_pin


def complete_run(elf_path, PIN):
    mu = create_m33_emu()
    load_firmware(elf_path, mu)
    res = run_verify_pin(elf_path, mu, PIN, 5000)
    result = res["result"]
    return {
        "ELF": elf_path,
        "PIN": PIN,
        "result": (result[0], result[1], result[2], result[3]),
        "finished": result[1],
        "errcode": res["errcode"],
    }


def dissect_dict(d):
    result = d["result"]
    if d["errcode"] != "":
        return "crash"
    if result[1] == 0:
        return "hang"
    if result[2] != 0 or result[0] != 0:
        return "bypass"
    if result[3] != 2:
        return "counter"
    else:
        return "no effect"


def write_results(run_data, output_path):
    fieldnames = [
        "position",
        "address",
        "register",
        "bit",
        "ELF",
        "PIN",
        "rval",
        "finished",
        "auth_val",
        "tryc_val",
        "label",
        "error",
    ]

    with open(output_path, mode="w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        for run in run_data:
            rval, cval, auth_val, tryc_val = run["result"]
            row = {
                "position": run.get("position", ""),
                "address": run.get("address", ""),
                "register": run.get("register", ""),
                "bit": run.get("bit", ""),
                "ELF": run["ELF"],
                "PIN": run["PIN"],
                "rval": rval,
                "finished": cval,
                "auth_val": auth_val,
                "tryc_val": tryc_val,
                "label": dissect_dict(run),
                "error": run["errcode"],
            }
            writer.writerow(row)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: python {sys.argv[0]} <path_to_elf>")
        sys.exit(1)

    runs = []
    path = sys.argv[2]

    for elf_path in sys.argv[1:]:
        for pin in ("11223344", "deadbe00"):
            runs.append(complete_run(elf_path, pin))

    write_results(runs, path)
