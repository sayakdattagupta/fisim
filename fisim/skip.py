import sys
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PC
from fisim.emu import create_m33_emu, load_firmware, run_verify_pin
from fisim.harness import dissect_dict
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
        print(f"Usage: python {sys.argv[0]} <path_to_elf>")
        sys.exit(1)

    elf_path = sys.argv[1]
    rundict = []

    for PIN in ["11223344"]:
        trace = trace_pin(elf_path, PIN)
        runs = len(trace)
        i = 0
        while i < runs:
            res = trace_pin_skip(elf_path, PIN, i)
            rundict.append(
                {
                    "Position": i,
                    "Address": hex(trace[i][0]),
                    "PIN": PIN,
                    "label": dissect_dict(res),
                }
            )
            i += 1

        bypassed = [d for d in rundict if d.get("label") == "bypass"]
        print(f"bypasses: {len(bypassed)}")
        if bypassed:
            print(*bypassed, sep="\n")
            print()

        hangs = [d for d in rundict if d.get("label") == "hang"]
        print(f"hangs: {len(hangs)}")

        countered = [d for d in rundict if d.get("label") == "counter"]
        print(f"counters: {len(countered)}")

        crashed = [d for d in rundict if d.get("label") == "crash"]
        print(f"crashes: {len(crashed)}")

        noeffect = [d for d in rundict if d.get("label") == "no effect"]
        print(f"no effect: {len(noeffect)}")
