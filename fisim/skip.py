import sys
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PC
from fisim.emu import create_m33_emu, load_firmware, run_verify_pin
from fisim.harness import dissect_dict


def trace_pin_skip(elf_path, PIN, position):
    mu = create_m33_emu()
    load_firmware(elf_path, mu)

    position = position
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

    for PIN in ["11223344"]:
        res = trace_pin_skip(elf_path, PIN, 49)
        result = res["result"]
        print(
            f"PIN: {PIN}, Result: {result[0]}, Finished: {result[1]}, auth_val: {result[2]}, tryc_val: {result[3]} Status: {dissect_dict(res)}"
        )
