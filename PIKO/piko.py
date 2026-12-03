from typing import Callable
# import pio_python as PIO
from pio_loader import load_PIO
PIO = load_PIO(False)


# -- EXECUTION --
PROGRAM_OFFSET_DEFAULT: int = 0x10

labels: dict[str, int] = {}

# -- SYNTAX --
COMMENT_SYMBOL: str = "!"
VALUE_SYMBOL:   str = "#"
BINARY_SYMBOL:  str = "b"
HEX_SYMBOL:     str = "x"

MIN_ARGS: int = 2

# -- INFORMATION --
error: str = ""

try:
    instruction_names = PIO.instruction_names
    instruction_codes = PIO.instruction_codes
except:
    instruction_names: dict[int, str] = {
        0:   "skip",
        1:   "stor",
        2:   "kopi",
        3:   "tkst",

        5:   "inkr",
        6:   "dekr",

        # binary operators
        8:   "bito", # binary and
        9:   "bior", # binary or
        10:   "bikr", # binary xor
        
        16:  "qump",
        
        255: "pauz"
    }
    instruction_codes: dict[str, int] = {}
    for i in instruction_names:
        instruction_codes[instruction_names[i]] = i


def set_error(error_text: str = "") -> None:
    global error
    error = error_text

# -- PARSING PIKO --
def get_value(code: str) -> int:
    if code.startswith(VALUE_SYMBOL):
        code = code[1:]
        return get_value(code) | 0b10000000
        # return read_memory(get_value(code))
    if code.startswith(HEX_SYMBOL):
        code = code.removeprefix(HEX_SYMBOL)
        return int(code, 16)
    elif code.startswith(BINARY_SYMBOL):
        code = code.removeprefix(BINARY_SYMBOL)
        return int(code, 2)
    return int(code)

def remove_comment(line: str) -> str:
    a = line.split(COMMENT_SYMBOL)
    return a[0]
def analyze_instruction(instruction: str, address: int) -> tuple[int, bool]:
    instruction_name, *args = instruction.split()

    # write byte codes for this instruction
    codes_count: int = 1
    if instruction_name == "tkst":
        codes_count += 2 # add 2 for address and text length
        text: str = " ".join(args[1:])
        codes_count += len(text)
    else:
        codes_count += len(args)
        codes_count = max(codes_count, 1 + MIN_ARGS)

    added_label: bool = instruction_name not in instruction_codes and instruction_name[0].isalpha() and not len(args)
    if added_label:
        labels[instruction_name] = address
    
    return codes_count, added_label
def parse_instruction(instruction: str, write: bool = True) -> bool:
    # remove the comments
    instruction = remove_comment(instruction)

    # if empty line, there is no instruction, but no error, so return True
    if instruction.isspace() or instruction == "":
        return True

    instruction_name, *_args = instruction.split()
    args: list[str] = []

    # label handling
    for arg in _args:
        if arg in labels:
            arg = str(labels[arg])
        args.append(arg)
    
    if instruction_name not in instruction_codes:
        set_error(f"Instrakwn \"{instruction_name}\" not ekzist!")
        return False

    # write byte codes for this instruction
    codes: list[int] = [instruction_codes[instruction_name]]
    if instruction_name == "tkst":
        codes.append(get_value(args[0])) # append the write address
        text: str = " ".join(args[1:])
        codes.append(len(text)) # append text length
        for char in text:
            codes.append(ord(char))
    else:
        for arg in args:
            codes.append(get_value(arg))

    if write:
        # write byte codes into program memory
        for code in codes:
            # PIO.write_program(PIO.R_PROGRAM_POINTER, code)
            PIO.write_program(code)
            PIO.increment_program_pointer()
        if len(codes) - 1 < MIN_ARGS:
            # PIO.MEMORY[PIO.R_PROGRAM_POINTER] += MIN_ARGS - len(codes) + 1
            PIO.set_program_pointer(PIO.get_program_pointer() + MIN_ARGS - len(codes) + 1)
    
    return True
def parse_text(text: str, analyze_other: Callable = lambda x, y: True) -> int:
    cleaned_code: str = ""
    for line in text.splitlines():
        cleaned_code += remove_comment(line) + "\n"

    analyzed_code: str = ""
    program_address: int = PIO.get_program_pointer()
    for line in cleaned_code.splitlines():
        if line.isspace() or line == "":
            continue

        length, added_label = analyze_instruction(line, program_address)
        
        if not added_label and analyze_other(line, program_address):
            analyzed_code += line + "\n"
            program_address += length

    # parse the instructions
    line_index: int = 0
    program_pointer: int = PIO.get_program_pointer()
    for line in analyzed_code.splitlines():
        if not parse_instruction(line):
            return line_index
        line_index += 1
    PIO.set_program_pointer(program_pointer)
    
    # PIO.program_running = True

    return -1
def parse_file(file_name: str, show_contents: bool = False) -> None:
    file = open(file_name, "r")
    code: str = file.read()
    file.close()

    if show_contents:
        print("-- Fyl ty instrakwn --")
        print(code)
    
    error_line_index: int = parse_text(code)
    if error_line_index >= 0:
        set_error(f"Fyl \"{file_name}\", lyn {error_line_index}: {error}")

def format_hex(value: int) -> str:
    str_hex: Callable = lambda num: 'x' + hex(num)[2:].zfill(2).upper()
    add_value_symbol: bool = False
    if value & 0b10000000 != 0:
        add_value_symbol = True
        value = value & 0b01111111
    str_value: str = str_hex(value)
    if add_value_symbol:
        str_value = VALUE_SYMBOL + str_value
    return str_value
def program_to_piko() -> str:
    parse: bool = True
    code: str = ""

    PIO.set_program_pointer(0)
    while parse:
        line: str = ""
        instruction: int = PIO.read_program()
        PIO.increment_program_pointer()
        # pointer += 1
        instruction_name: str = instruction_names[instruction]
        line += instruction_name

        if instruction_name == "tkst":
            address: int = PIO.read_program()
            PIO.increment_program_pointer()
            # pointer += 1
            line += ' '+ format_hex(address)

            text_length: int = PIO.read_program()
            PIO.increment_program_pointer()
            # pointer += 1
            line += ' '
            for i in range(len(text_length)):
                char: str = chr(PIO.read_program())
                PIO.increment_program_pointer()
                # pointer += 1
                line += char
        elif instruction_name == "pauz":
            parse = False
            # pointer = PIO.PROGRAM_SIZE
        else:
            for i in range(MIN_ARGS):
                arg: int = PIO.read_program()
                PIO.increment_program_pointer()
                # pointer += 1
                line += ' '+ format_hex(arg)
        line += "\n"
        code += line
    
    return code

# -- SETUP --
def setup_PIO() -> None:
    PIO.write(PIO.R_DATA_OFFSET, 0)
    PIO.write(PIO.R_PROGRAM_OFFSET, PROGRAM_OFFSET_DEFAULT)
    PIO.write(PIO.R_PROGRAM_POINTER, 0)
def setup() -> None:
    setup_PIO()