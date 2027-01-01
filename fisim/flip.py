import sys
import warnings
from capstone import CS_ARCH_ARM, CS_MODE_MCLASS, CS_MODE_THUMB, Cs
from fisim.emu import create_m33_emu, load_firmware, run_verify_pin
from fisim.harness import write_results
from fisim.trace import trace_pin
from unicorn import UC_HOOK_CODE
import unicorn.arm_const as arm_const

IGNORED_REGS = {"pc", "sp", "cpsr", "xpsr", "apsr", "ipsr", "epsr"}

md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
md.detail = True


def get_written_regs(address: int, code: bytes) -> list[str]:
    insn = next(md.disasm(code, address, count=1), None)
    if insn is None:
        return []

    _, regs_write = insn.regs_access()
    written = []
    for reg_id in regs_write:
        name = insn.reg_name(reg_id)
        if name and name.lower() not in IGNORED_REGS:
            written.append(name)

    return written


def capstone_to_unicorn_reg(reg_name: str) -> int | None:
    return getattr(arm_const, f"UC_ARM_REG_{reg_name.upper()}", None)


def trace_pin_flip(elf_path, PIN, position, register, bit_number):
    mu = create_m33_emu()
    load_firmware(elf_path, mu)
    counter = 0

    def hook_code(uc, address, size, user_data):
        nonlocal counter
        if position == (counter - 1):
            curr_reg = uc.reg_read(register)
            uc.reg_write(register, curr_reg ^ (1 << bit_number))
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
            for i, (addr, size, code_bytes) in enumerate(trace[:-1]):
                written_regs = get_written_regs(addr, code_bytes)

                for reg_name in written_regs:
                    uc_reg = capstone_to_unicorn_reg(reg_name)
                    if uc_reg is None:
                        warnings.warn(
                            f"Skipping unmapped register '{reg_name}' at {hex(addr)}"
                            f" (position {i})",
                            RuntimeWarning,
                            stacklevel=2,
                        )
                        continue

                    for bit in range(32):
                        res = trace_pin_flip(elf_path, PIN, i, uc_reg, bit)
                        result = res["result"]
                        rundict.append(
                            {
                                "position": i,
                                "address": hex(addr),
                                "register": reg_name,
                                "bit": bit,
                                "ELF": elf_path,
                                "PIN": PIN,
                                "result": (result[0], result[1], result[2], result[3]),
                                "finished": result[1],
                                "errcode": res["errcode"],
                            }
                        )

    write_results(rundict, "results/flip_v0.csv")
