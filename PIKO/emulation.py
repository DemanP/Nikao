import pio as PIO
import os, sys, time, msvcrt
import colors as CS

# returns string of a last pressed/hold key
def fetch_key() -> str:
    return chr(ord(msvcrt.getch())) if msvcrt.kbhit() else ''

os.chdir(os.path.dirname(os.path.abspath(__file__)))

# -- EXECUTION --
PROGRAM_OFFSET_DEFAULT: int = 0x10
stop_key: str = 'e'

running: bool = True
labels: dict[str, int] = {}
MIN_WAIT_TIME: float = 1 / 60
wait_time: float = MIN_WAIT_TIME

# -- SYNTAX --
COMMENT_SYMBOL: str = "!"
VALUE_SYMBOL:   str = "#"
BINARY_SYMBOL:  str = "b"
HEX_SYMBOL:     str = "x"

# -- DISPLAY MODES --
# 0 - decimal (default)
# 1 - hex
# 2 - ASCII character
display_mode: int = 0
display_mode_names: list[str] = ["dehimal", "xeks", "tekst"]

# -- INFORMATION --
error: str = ""
help_info: str =\
f'''
Emulejwn ty komand:
-x | --xelp                         - print xelp info
--                                  - eksit
-d | --displej <mod>                - cenq displej mod (0 - dehimal, 1 - xeks, 2 - tekst)
    Eksampl: -d 2
-e | --eksekjut <vejt tym>          - eksekjut program antil pauz; vejt tym is ty sekond
-f | --fyl
    <fyl nejm> <vejt tym> <ty fleg> - wryt ty isntrackwn from e fyl to eksekjut kivi; vejt tym is ty sekond
    Ty fleg:
        -w  = wov fyl ty instrakwn
    Eksampl: -f test.piko 1 -w
-k | --klir <ty mod>                - klir
    Ty mod:
        -k   = klir ol
        -k d = klir data
        -k p = klir program
        -k l = klir ty lejbel
    Eksampl: -k m l <= klir memori to ty lejbel
-p | --pojnt <program ad'res'>      - muv program pojnter tu program ad'res'
    Ty eksampl:
        -p xAE
        -p lejbl  <= muv tu lejbl


PIKO ty instrakwn:
{CS.cKeyword}stor{CS.cReset} <ad'res'> <valju>                    = stor valju in ad'res'
    Eksampl: stor 0 174
{CS.cKeyword}tkst{CS.cReset} <ad'res'> <tekst>                    = stor tekst in ad'res'
    Eksampl: tkst 0 Xelo vorld!

{CS.cKeyword}inkr{CS.cReset} <ad'res'>                            = inkrement valju in ad'res'
    Eksampl: inkr 0
    174 in ad'res' 0 => 175 in ad'res' 0
{CS.cKeyword}ksor{CS.cReset} <ad'res'> <valju>                    = ekslusiv or bitvin valju in ad'res' to valju to stor in ad'res'

{CS.cKeyword}qump{CS.cReset} <program ad'res'> <koniwn ad'res'>   = qump tu ad'res' if valji in kondiwn ad'res' is 0
    Eksampl: qump 3
    Nout: jus program kao tu get ad'res'

{CS.cKeyword}pauz{CS.cReset}                                      = pauz ty instrakwn

Jus ! simbol for ty kom'ent.
Jus #<ad'res'> tu rid valju.
    Eksampl: stor #0 174
    62 in ad'res' 0 => stor 62 174
'''


def set_error(error_text: str) -> None:
    global error
    error = error_text

# -- DISPLAYING INFO --
def clear_screen() -> None:
    os.system("cls")
def combine_text_horizontally(left: str, right: str, left_max_length: int) -> str:
    combined: str = ""
    left_lines: list[str] = left.splitlines()
    right_lines: list[str] = right.splitlines()
    combined_lines_count: int = max(len(left_lines), len(right_lines))
    for line_index in range(combined_lines_count):
        if line_index < len(left_lines):
            left_line: str = left_lines[line_index]
            left_length: int = len(left_line)
            for color in CS.ALL_COLORS:
                if color in left_line:
                    left_length -= (len(color)) * left_line.count(color)
            combined += left_line
            combined += " " * (left_max_length - left_length)
        else:
            combined += " " * left_max_length

        if line_index < len(right_lines):
            combined += right_lines[line_index]
        combined += '\n'
    
    return combined

def refresh() -> None:
    clear_screen()
    print("-- PIKO Emulejwn --")

    registers_interface: str = ""
    registers_interface += f"[TY REQISTER | {PIO.REGISTERS_COUNT}]\n"
    registers_interface += get_registers_interface()

    data_interface: str = ""
    data_interface += f"[DATA BLOK | {PIO.MEMORY[PIO.R_DATA_OFFSET]} ofset | {PIO.DATA_SIZE} ty byt]"
    data_interface += f"[Displej mod: {display_mode_names[display_mode]}]\n"
    data_interface += get_data_interface()

    program_interface: str = ""
    program_interface += f"[PROGRAM BLOK | {PIO.MEMORY[PIO.R_PROGRAM_OFFSET]} ofset | {PIO.PROGRAM_SIZE} ty byt]\n"
    program_interface += get_program_interface()

    print(combine_text_horizontally(
        registers_interface + data_interface,
        program_interface,
        (PIO.LINE_SIZE + 4) * 4
    ))

    if len(labels):
        print()
        print("Ty lejbel")
        for i, label in enumerate(labels):
            print(CS.cLabels[i % len(CS.cLabels)] + f"{label} - x{hex(labels[label])[2:].zfill(2).upper()}" + CS.cReset)

    print()
    print(f"{CS.cDebug}[?] --xelp or -x for xelp{CS.cReset}")
    if error:
        print()
        print(f"{CS.cError}{error}{CS.cReset}")
        set_error("")
def get_bytearray_interface(ba: bytearray, start: int, end: int, mode: int = 0, highlights: dict[int, list[str]] = {}) -> None:
    interface: str = ""
    
    MAX_EMPTY_SYMBOL_VALUE: int = 32
    line_length: int = 16
    value_width: int = 4
    if mode == 2:
        value_width = 1
        # line_length *= 2
    line: str = "─" * line_length * value_width

    start_line: bool = True
    interface += "┌" + line + "┐\n"
    for index in range(start, end):
        if start_line:
            interface += "│"
            start_line = False
        value: int = ba[index]
        value_text: str = str(value)
        if mode == 0:
            value_text = "{0:{width}}".format(value_text, width=value_width)
        elif mode == 1:
            value_text = "x" + hex(value)[2:].zfill(2).upper()
            value_text = "{0:{width}}".format(value_text, width=value_width)
        elif mode == 2:
            if value < MAX_EMPTY_SYMBOL_VALUE:
                value_text = ' '
            else:
                value_text = chr(value)

        current_highlights: list[str] = []
        if index in highlights:
            current_highlights = highlights[index]
        elif -1 in highlights:
            current_highlights = highlights[-1]
        if len(current_highlights):
            value_text_copy = value_text
            value_text = ""
            for char_index, char in enumerate(value_text_copy):
                highlight_index: int = int(char_index / len(value_text_copy) * len(current_highlights))
                value_text += current_highlights[highlight_index]
                value_text += char
            value_text += CS.cReset
        
        interface += value_text
        if (index - start) % line_length == line_length - 1:
            interface += "│\n"
            start_line = True
    
    if (end - start) % line_length != 0:
        print()
    interface += "└" + line + "┘\n"

    return interface
def get_registers_interface() -> str:
    highlights: dict[int, list[str]] = {
        -1: [CS.cRegister]
    }
    return get_bytearray_interface(
        PIO.MEMORY,
        PIO.R_0,
        PIO.R_0 + PIO.REGISTERS_COUNT,
        mode = 1, # display registers in hex
        highlights = highlights
    )
def get_data_interface() -> str:
    # end: int = PIO.MEMORY_SIZE
    # if display_mode == 2:
    #     end -= 16
    
    return get_bytearray_interface(
        PIO.MEMORY,
        PIO.global_data_address(0),
        PIO.global_data_address(PIO.DATA_SIZE),
        mode = display_mode
    )
def get_program_interface() -> str:
    highlights: dict[int, list[str]] = {
        (PIO.global_program_address(PIO.MEMORY[PIO.R_PROGRAM_POINTER])): [CS.cHighlight]
    }
    
    for i, label in enumerate(labels):
        label_address: int = PIO.global_program_address(labels[label])
        if label_address not in highlights:
            highlights[label_address] = []
        highlights[label_address].append(CS.cLabels[i % len(CS.cLabels)])

    return get_bytearray_interface(
        PIO.MEMORY,
        PIO.global_program_address(0),
        PIO.global_program_address(PIO.PROGRAM_SIZE),
        mode = 1, # print program in hex mode
        highlights = highlights
    )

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
        codes_count = max(codes_count, 1 + PIO.MIN_ARGS)

    added_label: bool = instruction_name not in PIO.instruction_codes and instruction_name[0].isalpha() and not len(args)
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
    
    if instruction_name not in PIO.instruction_codes:
        set_error(f"Instrakwn \"{instruction_name}\" not ekzist!")
        return False

    # write byte codes for this instruction
    codes: list[int] = [PIO.instruction_codes[instruction_name]]
    if instruction_name == "tkst":
        codes.append(int(args[0])) # append the write address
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
        if len(codes) - 1 < PIO.MIN_ARGS:
            PIO.MEMORY[PIO.R_PROGRAM_POINTER] += PIO.MIN_ARGS - len(codes) + 1
    
    return True
def parse_text(text: str) -> int:
    cleaned_code: str = ""
    for line in text.splitlines():
        cleaned_code += remove_comment(line) + "\n"

    analyzed_code: str = ""
    program_address: int = PIO.get_program_pointer()
    for line in cleaned_code.splitlines():
        if line.isspace() or line == "":
            continue

        length, added_label = analyze_instruction(line, program_address)
        
        if not added_label:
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
    
    PIO.program_running = True

    refresh()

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

def program_to_piko() -> str:
    def format_value(value: int) -> str:
        str_hex: function = lambda num: 'x' + hex(num)[2:].zfill(2).upper()
        add_value_symbol: bool = False
        if value & 0b10000000 != 0:
            add_value_symbol = True
            value = value & 0b01111111
        str_value: str = str_hex(value)
        if add_value_symbol:
            str_value = VALUE_SYMBOL + str_value
        return str_value

    parse: bool = True
    code: str = ""

    PIO.set_program_pointer(0)
    while parse:
        line: str = ""
        instruction: int = PIO.read_program()
        PIO.increment_program_pointer()
        # pointer += 1
        instruction_name: str = PIO.instruction_names[instruction]
        line += instruction_name

        if instruction_name == "tkst":
            address: int = PIO.read_program()
            PIO.increment_program_pointer()
            # pointer += 1
            line += ' '+ format_value(address)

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
            for i in range(PIO.MIN_ARGS):
                arg: int = PIO.read_program()
                PIO.increment_program_pointer()
                # pointer += 1
                line += ' '+ format_value(arg)
        line += "\n"
        code += line
    
    return code

# -- CONSOLE --
def exec_command(command: str) -> None:
    global wait_time
    command, *args = command.split()
    if command == "--":
        global running
        running = False
        print(f"{CS.cDebug}Eksit{CS.cReset}")
    elif command in ("-d", "--displej"):
        global display_mode
        d_type = args[0]
        display_mode = int(d_type)
    elif command in ("-x", "--xelp"):
        clear_screen()
        print(help_info)
        input("Pres Enter tu ekzit...")
    elif command in ("-f", "--fyl"):
        file_name, *args = args
        try:
            wait_time = float(args[0])
        except:
            wait_time = MIN_WAIT_TIME
        parse_file(file_name, "-w" in args)
    elif command in ("-k", "--klir"):
        clean_mode: list[str] = ["d", "p", "l"] # default clean mode is cleaning all
        if len(args):
            clean_mode = args
        if "d" in clean_mode:
            PIO.MEMORY[PIO.R_DATA_OFFSET] = 0
            for i in range(PIO.DATA_SIZE):
                PIO.write_data(i, 0)
        if "p" in clean_mode:
            PIO.MEMORY[PIO.R_PROGRAM_OFFSET] = PROGRAM_OFFSET_DEFAULT

            PIO.set_program_pointer(0)
            for i in range(PIO.DATA_SIZE):
                PIO.write_program(0)
                PIO.increment_program_pointer()
            PIO.set_program_pointer(0)
        if "l" in clean_mode:
            labels.clear()
    elif command in ("-e", "--eksekjut"):
        try:
            wait_time = float(args[0])
        except:
            wait_time = MIN_WAIT_TIME
        if not wait_time:
            print(f"Pres \"{stop_key.upper()}\" tu stop")
        PIO.program_running = True
    elif command in ("-p", "--pojnter"):
        address: int = 0
        if len(args):
            address_arg: str = args[0]
            if address_arg in labels:
                address = labels[address_arg]
            else:
                address = get_value(address_arg)
        PIO.set_program_pointer(address)
    elif command in ("-s", "--sejv"):
        file_name: str = args[0]
        code: str = program_to_piko()
        if file_name:
            file = open(file_name, "w")
            file.write(code)
            file.close()
def console() -> None:
    global running

    while running:
        # if program is running
        while PIO.program_running:
            PIO.exec_current_instruction()
            if error:
                PIO.program_running = False
            elif wait_time:
                refresh()
                print(f"Pres \"{stop_key.upper()}\" tu stop")
                time.sleep(wait_time)

            input_key: str = fetch_key()
            if input_key == stop_key:
                PIO.program_running = False

        # and this all is live writing and executing the program
        refresh()

        instruction: str = input(">>> ")
        
        if instruction == "" or instruction.isspace():
            PIO.exec_current_instruction()
            # PIO.program_write_pointer = PIO.R_PROGRAM_POINTER
        elif instruction.startswith("-"):
            exec_command(instruction)
        else:
            _, added_label = analyze_instruction(instruction, PIO.get_program_pointer())
            if added_label:
                continue

            program_pointer: int = PIO.get_program_pointer()
            parse_result: bool = parse_instruction(instruction)
            PIO.set_program_pointer(program_pointer)
            if parse_result:
                PIO.exec_current_instruction()

# -- SETUP --
def setup_PIO() -> None:
    PIO.MEMORY[PIO.R_DATA_OFFSET] = 0
    PIO.MEMORY[PIO.R_PROGRAM_OFFSET] = PROGRAM_OFFSET_DEFAULT
    PIO.MEMORY[PIO.R_PROGRAM_POINTER] = 0



def main() -> None:
    setup_PIO()

    # parse PIKO file if it was given as an argument for this Python file
    if len(sys.argv) > 1:
        global wait_time
        wait_time = MIN_WAIT_TIME
        parse_file(sys.argv[1])
    
    console()

if __name__ == "__main__":
    main()