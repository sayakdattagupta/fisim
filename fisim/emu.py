import sys
from fisim.elf import load_segments, get_symbol_addr
from unicorn import *
from unicorn.arm_const import UC_CPU_ARM_CORTEX_M33


def create_m33_emu():
    mu = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
    mu.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_M33)
    mu.mem_map(0x10000000, 4 * 1024 * 1024, UC_PROT_READ | UC_PROT_EXEC)
    mu.mem_map(0x20000000, 520 * 1024, UC_PROT_ALL)
    return mu


def load_firmware(elf_path, mu):
    segments = load_segments(elf_path)
    for address, p_memsiz, data in segments:
        mu.mem_write(address, data)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: python {sys.argv[0]} <path_to_elf>")
        sys.exit(1)

    elf_path = sys.argv[1]
    mu = create_m33_emu()

    load_firmware(elf_path, mu)

    for symbol_name in ["verify_pin", "cpin", "upin"]:
        addr = get_symbol_addr(elf_path, symbol_name)
        if symbol_name == "verify_pin":
            db = mu.mem_read(addr, 2)
        else:
            db = mu.mem_read(addr, 4)
        print(f"data at {symbol_name} is {db.hex()}")
