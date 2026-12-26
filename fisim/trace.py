import sys
from unicorn import UC_HOOK_CODE
from fisim.emu import create_m33_emu, load_firmware, run_verify_pin
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS


def trace_pin(elf_path, PIN):
    mu = create_m33_emu()
    load_firmware(elf_path, mu)

    trace: list[tuple[int, int]] = []

    def hook_code(uc, address, size, user_data):
        dat = bytes(uc.mem_read(address, size))
        trace.append((address, size, dat))

    mu.hook_add(UC_HOOK_CODE, hook_code)

    run_verify_pin(elf_path, mu, PIN)
    return trace


def trace_translator(trace):
    translator = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    translator.detail = True
    for insn in translator.disasm(trace[2], trace[0]):
        print(f"0x{insn.address:08x}: {trace[1]} {insn.mnemonic} {insn.op_str}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: python {sys.argv[0]} <path_to_elf>")
        sys.exit(1)

    elf_path = sys.argv[1]

    for PIN in ["deadbeef", "11223344", "deadbe00"]:
        res = trace_pin(elf_path, PIN)
        print(f"PIN: {PIN}, Length: {len(res)}")
        if PIN == "11223344":
            for entry in res:
                trace_translator(entry)
