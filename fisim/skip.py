import sys
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PC
from fisim.emu import create_m33_emu, load_firmware, run_verify_pin
from fisim.harness import write_results
from fisim.trace import trace_pin


def trace_pin_skip(elf_path, PIN, position):
    mu = create_m33_emu()
    load_firmware(elf_path, mu)
    counter = 0

    def hook_code(uc, address, size, user_data):
        nonlocal counter
        if position == counter:
            uc.reg_write(UC_ARM_REG_PC, (address + size) | 1)
        counter += 1

    mu.hook_add(UC_HOOK_CODE, hook_code)
    return run_verify_pin(elf_path, mu, PIN)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: python {sys.argv[0]} <path_to_elf> ...")
        sys.exit(1)

    elfp = sys.argv[1:]
    rundict = []
    for PIN in ["11223344", "deadbe00"]:
        for elf_path in elfp:
            print(f"=== {elf_path} (PIN: {PIN}) ===")

            trace = trace_pin(elf_path, PIN)
            runs = len(trace)
            i = 0
            while i < runs:
                res = trace_pin_skip(elf_path, PIN, i)
                result = res["result"]
                rundict.append(
                    {
                        "position": i,
                        "address": hex(trace[i][0]),
                        "ELF": elf_path,
                        "PIN": PIN,
                        "result": (result[0], result[1], result[2], result[3]),
                        "finished": result[1],
                        "errcode": res["errcode"],
                    }
                )
                i += 1

    write_results(rundict, "results/skip_v0.csv")
