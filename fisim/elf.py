import sys
from elftools.elf.elffile import ELFFile


def load_segments(file_path):
    with open(file_path, "rb") as f:
        elf = ELFFile(f)
        seg = []

        for segment in elf.iter_segments(type="PT_LOAD"):
            p_vaddr = segment["p_vaddr"]
            p_memsz = segment["p_memsz"]
            raw_bytes = segment.data()
            seg.append((p_vaddr, p_memsz, raw_bytes))

        return seg


def get_symbol_addr(file_path, symbol_name):
    with open(file_path, "rb") as f:
        elf = ELFFile(f)
        symtab = elf.get_section_by_name(".symtab")
        if symtab is None:
            raise ValueError("ELF file does not contain a .symtab section")

        symbols = symtab.get_symbol_by_name(symbol_name)
        if not symbols:
            raise ValueError(f"Symbol '{symbol_name}' not found in .symtab")

        symbol = symbols[0]
        address = symbol["st_value"]

        if symbol["st_info"]["type"] == "STT_FUNC":
            address &= ~1

        return address


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: python {sys.argv[0]} <path_to_elf>")
        sys.exit(1)

    elf_path = sys.argv[1]
    seg = load_segments(elf_path)

    for p_vaddr, p_memsz, raw_bytes in seg:
        preview = raw_bytes[:16].hex()
        print(
            f"p_vaddr: {hex(p_vaddr)}, p_memsz: {p_memsz}, raw_byte (first 16B): {preview}"
        )

    for symbol_name in ["verify_pin", "cBytes", "tryc", "cpin", "upin", "auth"]:
        addr = get_symbol_addr(elf_path, symbol_name)
        print(f"symbol address for {symbol_name} is {hex(addr)}")
