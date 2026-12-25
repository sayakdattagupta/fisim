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
