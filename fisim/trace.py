import sys
from unicorn import UC_HOOK_CODE
from fisim.emu import create_m33_emu, load_firmware, run_verify_pin


def trace_pin(elf_path, PIN):
    mu = create_m33_emu()
    load_firmware(elf_path, mu)

    trace: list[tuple[int, int]] = []

    def hook_code(uc, address, size, user_data):
        trace.append((address, size))

    mu.hook_add(UC_HOOK_CODE, hook_code)

    run_verify_pin(elf_path, mu, PIN)
    return trace


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: python {sys.argv[0]} <path_to_elf>")
        sys.exit(1)

    elf_path = sys.argv[1]

    for PIN in ["deadbeef", "11223344", "deadbe00"]:
        res = trace_pin(elf_path, PIN)
        print(f"PIN: {PIN}, length of result: {len(res)}")
