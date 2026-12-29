import sys
from fisim.elf import load_segments, get_symbol_addr
from fisim.harness import dissect_dict
from unicorn import *
from unicorn.arm_const import *


def create_m33_emu():
    mu = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
    mu.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_M33)
    mu.mem_map(0x10000000, 4 * 1024 * 1024, UC_PROT_READ | UC_PROT_EXEC)
    mu.mem_map(0x20000000, 520 * 1024, UC_PROT_ALL)
    mu.mem_write(0x10000000, b"\xff" * 4 * 1024 * 1024)
    return mu


def load_firmware(elf_path, mu):
    segments = load_segments(elf_path)
    for address, p_memsiz, data in segments:
        mu.mem_write(address, data)


def run_verify_pin(elf_path, mu, PIN, limit=5000):
    STOP_ADDR = 0x10001000
    upin_addr = get_symbol_addr(elf_path, "upin")
    verify_pin = get_symbol_addr(elf_path, "verify_pin")
    auth_addr = get_symbol_addr(elf_path, "auth")
    tryc_addr = get_symbol_addr(elf_path, "tryc")
    mu.mem_write(upin_addr, bytes.fromhex(PIN))
    sp_addr = 0x20082000
    lr_addr = STOP_ADDR | 1
    mu.reg_write(UC_ARM_REG_SP, sp_addr)
    mu.reg_write(UC_ARM_REG_LR, lr_addr)
    err = ""
    try:
        mu.emu_start((verify_pin | 1), STOP_ADDR, count=limit)
    except UcError as e:
        err = e
    cval = mu.reg_read(UC_ARM_REG_PC)
    rval = mu.reg_read(UC_ARM_REG_R0)
    auth_val = int.from_bytes(mu.mem_read(auth_addr, 4), "little", signed=True)
    tryc_val = int.from_bytes(mu.mem_read(tryc_addr, 4), "little", signed=True)
    return {
        "result": (rval, cval == STOP_ADDR, auth_val, tryc_val),
        "finished": (err == ""),
        "errcode": err,
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: python {sys.argv[0]} <path_to_elf>")
        sys.exit(1)

    elf_path = sys.argv[1]

    for PIN in ["deadbeef", "11223344"]:
        for lcount in [5000, 10]:
            mu = create_m33_emu()
            load_firmware(elf_path, mu)
            res = run_verify_pin(elf_path, mu, PIN, lcount)
            result = res["result"]
            print(
                f"PIN: {PIN}, Result: {result[0]}, Finished: {result[1]}, auth_val: {result[2]}, tryc_val: {result[3]} Error: {'None' if res['errcode'] == '' else res['errcode']}"
            )
            print(f"{dissect_dict(res)}")

    mu = create_m33_emu()
    res = run_verify_pin(elf_path, mu, "", lcount)
    result = res["result"]
    print(
        f"PIN: EMPTY CHIP, Result: {result[0]}, Finished: {result[1]}, auth_val: {result[2]}, tryc_val: {result[3]}, Error: {'None' if res['errcode'] == '' else res['errcode']}"
    )
    print(f"{dissect_dict(res)}")
