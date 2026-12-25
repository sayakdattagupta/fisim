import sys
from fisim.elf import load_segments, get_symbol_addr
from unicorn import *
from unicorn.arm_const import *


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


def run_verify_pin(elf_path, mu, PIN):
    upin_addr = get_symbol_addr(elf_path, "upin")
    verify_pin = get_symbol_addr(elf_path, "verify_pin")
    mu.mem_write(upin_addr, bytes.fromhex(PIN))
    sp_addr = 0x20002000
    lr_addr = 0x10001001
    mu.reg_write(UC_ARM_REG_SP, sp_addr)
    mu.reg_write(UC_ARM_REG_LR, lr_addr)
    mu.emu_start((verify_pin | 1), 0x10001000)
    return mu.reg_read(UC_ARM_REG_R0)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: python {sys.argv[0]} <path_to_elf>")
        sys.exit(1)

    elf_path = sys.argv[1]

    for PIN in ["deadbeef", "11223344"]:
        mu = create_m33_emu()
        load_firmware(elf_path, mu)

        res = run_verify_pin(elf_path, mu, PIN)
        print(f"PIN: {PIN}, result: {res}")
