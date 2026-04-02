# Student information
# Name: Atakan Bora
# Surname: Gökberk
# ID: 2100531

import sys
import glob
import os


def load_opcode_map():
    return {
        "ADD":  ("R", 0b10001011000),
        "SUB":  ("R", 0b11001011000),

        "ADDI": ("I", 0b1001000100),
        "SUBI": ("I", 0b1101000100),

        "LDUR": ("D", 0b11111000010),
        "STUR": ("D", 0b11111000000),

        "CBZ":  ("CB", 0b10110100),

        "B":    ("B", 0b000101)
    }


def to_twos_complement(val, bits):
    return val & ((1 << bits) - 1)


def clean_token(token):
    return token.replace("#", "")


def encode_instruction(line, opcode_map):

    line = line.split("//")[0].strip()

    line = line.replace(",", "")
    line = line.replace("[", "")
    line = line.replace("]", "")

    tokens = line.split()
    if not tokens:
        return None

    instr = tokens[0]

    if instr not in opcode_map:
        raise ValueError(f"Unknown instruction {instr}")

    fmt, opcode = opcode_map[instr]

    if fmt == "R":
        Rd = int(tokens[1][1:])
        Rn = int(tokens[2][1:])
        Rm = int(tokens[3][1:])

        return (
            (opcode << 21) |
            (Rm << 16) |
            (0 << 10) |
            (Rn << 5) |
            Rd
        )

    elif fmt == "I":
        Rd = int(tokens[1][1:])
        Rn = int(tokens[2][1:])
        imm = int(clean_token(tokens[3]))

        imm = to_twos_complement(imm, 12)

        return (
            (opcode << 22) |
            (imm << 10) |
            (Rn << 5) |
            Rd
        )

    elif fmt == "D":
        Rt = int(tokens[1][1:])
        Rn = int(tokens[2][1:])
        addr = int(clean_token(tokens[3]))

        addr = to_twos_complement(addr, 9)

        return (
            (opcode << 21) |
            (addr << 12) |
            (0 << 10) |
            (Rn << 5) |
            Rt
        )

    elif fmt == "CB":
        Rt = int(tokens[1][1:])
        offset = int(clean_token(tokens[2]))

        offset = to_twos_complement(offset, 19)

        return (
            (opcode << 24) |
            (offset << 5) |
            Rt
        )

    elif fmt == "B":
        offset = int(clean_token(tokens[1]))

        offset = to_twos_complement(offset, 26)

        return (
            (opcode << 26) |
            offset
        )


def main():
    opcode_map = load_opcode_map()

    if not os.path.exists("outputs"):
        os.makedirs("outputs")

    test_files = sorted(glob.glob("tests/*.s"))

    if not test_files:
        print("No test files found", file=sys.stderr)
        sys.exit(1)

    for input_file in test_files:
        base = os.path.splitext(os.path.basename(input_file))[0]
        out_path = f"outputs/{base}.hex"

        with open(input_file) as fin, open(out_path, 'w') as fout:
            for line in fin:
                line = line.strip()

                if not line or line.startswith("//"):
                    continue

                try:
                    code = encode_instruction(line, opcode_map)
                    if code is not None:
                        fout.write(f"0x{code:08X}\n")
                except Exception as e:
                    print(f"Error in line: {line}", file=sys.stderr)
                    raise e


if __name__ == "__main__":
    main()
