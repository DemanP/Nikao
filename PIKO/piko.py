import pio_python
from typing import Callable
# import pio_python as PIO
from pio_loader import load_PIO
PIO = load_PIO(True)


# -- EXECUTION --
PROGRAM_OFFSET_DEFAULT: int = 0x10

labels: dict[str, int] = {}

# -- SYNTAX --
COMMENT_SYMBOL:  str = "!"
VALUE_SYMBOL:    str = "#"
REGISTER_SYMBOL: str = "_"
BINARY_SYMBOL:   str = "b"
HEX_SYMBOL:      str = "x"

MIN_ARGS: int = pio_python.MIN_ARGS
MAX_ARGS: int = pio_python.MAX_ARGS

instruction_names_full: dict[int, str] = pio_python.instruction_names
instruction_codes_full: dict[str, int] = pio_python.instruction_codes
instruction_names: dict[int, str] = instruction_names_full.copy()
instruction_codes: dict[str, int] = instruction_codes_full.copy()
# remove "regi" instruction as its just a pure PIO instruction
# and PIKO uses stor _X -- instead
instruction_names.pop(instruction_codes.get("regi", -1), "")
instruction_codes.pop("regi", "")

# -- INFORMATION --
error: str = ""

def set_error(error_text: str = "") -> None:
    global error
    error = error_text

# -- PARSING PIKO --
def get_value(code: str) -> int:
    if code.startswith(HEX_SYMBOL):
        code = code.removeprefix(HEX_SYMBOL)
        return int(code, 16)
    elif code.startswith(BINARY_SYMBOL):
        code = code.removeprefix(BINARY_SYMBOL)
        return int(code, 2)
    elif not code.isnumeric():
        arg_error: str = f"Argument typ \"{code}\" not eksist"
        if code.startswith("0x"):
            arg_error += f", ju min \"x{code.removeprefix("0x")}\"?"
        elif code.startswith("0b"):
            arg_error += f", ju min \"b{code.removeprefix("0b")}\"?"
        set_error(arg_error)
        return -1
    return int(code)
def is_referencing(arg: str) -> bool:
    return arg.startswith(VALUE_SYMBOL)
def unreference(arg: str) -> str:
    return arg.removeprefix(VALUE_SYMBOL)
def is_register(arg: str) -> bool:
    return arg.startswith(REGISTER_SYMBOL)
def unregister(arg: str) -> str:
    return HEX_SYMBOL + arg.removeprefix(REGISTER_SYMBOL)

def remove_comment(line: str) -> str:
    a = line.split(COMMENT_SYMBOL)
    return a[0]
def analyze_instruction(instruction: str, address: int) -> tuple[int, bool]:
    instruction_name, *args = instruction.split()

    if len(args) > MAX_ARGS:
        set_error(f"Maks ty argument is {MAX_ARGS}")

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
    instruction_code: int = instruction_codes[instruction_name]

    # write byte codes for this instruction
    codes: list[int] = []
    mode_mask: int = 0b00000000

    register_instruction: bool = False
    for i, arg in enumerate(args):
        mode_mask = mode_mask >> 1
        if is_referencing(arg):
            mode_mask = mode_mask | 0b10000000
            arg = unreference(arg)
        if is_register(arg):
            register_instruction = True
        args[i] = arg
    if not register_instruction:
        for arg in args:
            value: int = get_value(arg)
            if value < 0:
                return False
            codes.append(value)
    else:
        arg0: str = args[0]
        arg1: str = args[1]
        if is_register(arg0) and is_register(arg1):
            instruction_code = instruction_codes_full["regi_rr"]
            arg0 = unregister(arg0)
            arg1 = unregister(arg1)
        elif is_register(arg0):
            instruction_code = instruction_codes_full["regi_rv"]
            arg0 = unregister(arg0)
        elif is_register(arg1):
            instruction_code = instruction_codes_full["regi_ar"]
            arg1 = unregister(arg1)
        codes.append(get_value(arg0))
        codes.append(get_value(arg1))
    codes.insert(0, instruction_code | mode_mask) # insert the instruction name before the codes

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
        instruction_name: str = instruction_names[instruction]
        line += instruction_name

        # if instruction_name == "tkst":
        #     address: int = PIO.read_program()
        #     PIO.increment_program_pointer()
        #     line += ' '+ format_hex(address)

        #     text_length: int = PIO.read_program()
        #     PIO.increment_program_pointer()
        #     line += ' '
        #     for i in range(len(text_length)):
        #         char: str = chr(PIO.read_program())
        #         PIO.increment_program_pointer()
        #         line += char
        if instruction_name == "pauz":
            parse = False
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