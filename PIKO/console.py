import piko as PIKO
from piko import PIO
import colors as CS
import os, sys, time, msvcrt, textwrap, keyboard

# returns string of a last pressed/hold key
def fetch_key() -> int:
    return ord(msvcrt.getch()) if msvcrt.kbhit() else -1
def fetch_key_string() -> str:
    key: int = fetch_key()
    return chr(key) if key >= 0 else ''

stop_key: str = 'e' # stop program execution key

# -- DISPLAY MODES --
# 0 - decimal (default)
# 1 - hex
# 2 - ASCII character
display_mode: int = 0
display_mode_names: list[str] = ["dehimal", "xeks", "tekst"]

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
-i | --input                        - setap PIO input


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

running: bool = True
MIN_WAIT_TIME: float = 1 / 60
wait_time: float = MIN_WAIT_TIME

input_address: int = PIO.R_F
input_keys: list[str] = []

runtime_commands: dict[int, list[str]] = {}

program_running: bool = False

ignore_input: bool = False
waiting_for_console_input: bool = False

# -- HOTKEYS --
hotkey_decr_data_offset:    str = "Ctrl+A"
hotkey_incr_data_offset:    str = "Ctrl+D"
hotkey_decr_program_offset: str = "Alt+A"
hotkey_incr_program_offset: str = "Alt+D"


LINE_SIZE: int = 16

# -- ADITIONAL MEMORY READING --
def global_program_address(address: int) -> int:
    return PIO.global_address(PIO.read(PIO.R_PROGRAM_OFFSET), PIO.PROGRAM_SIZE, address)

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
    MARGIN: int = (LINE_SIZE + 4) * 4

    clear_screen()
    print("-- PIKO Emulejwn --")

    registers_interface: str = ""
    registers_interface += f"[TY REQISTER | {PIO.REGISTERS_COUNT}]\n"
    registers_interface += get_registers_interface()

    data_interface: str = ""
    data_interface += f"[DATA BLOK | {PIO.read(PIO.R_DATA_OFFSET)} ofset | {PIO.DATA_SIZE} ty byt]"
    data_interface += f"[Displej mod: {display_mode_names[display_mode]}]\n"
    data_interface += get_data_interface()
    data_help: str =\
f'''{CS.cKeyword}{hotkey_decr_data_offset}{CS.cReset} - decrement data offset
{CS.cKeyword}{hotkey_incr_data_offset}{CS.cReset} - increment data offset'''

    program_interface: str = ""
    program_interface += f"[PROGRAM BLOK | {PIO.read(PIO.R_PROGRAM_OFFSET)} ofset | {PIO.PROGRAM_SIZE} ty byt]\n"
    program_interface += get_program_interface()
    program_help: str =\
f'''{CS.cKeyword}{hotkey_decr_program_offset}{CS.cReset} - decrement program offset
{CS.cKeyword}{hotkey_incr_program_offset}{CS.cReset} - increment program offset'''

    print(combine_text_horizontally(
        registers_interface + data_interface,
        program_interface,
        MARGIN
    ))
    print(combine_text_horizontally(
        data_help,
        program_help,
        MARGIN
    ))

    if len(PIKO.labels):
        print()
        print("Ty lejbel")
        for i, label in enumerate(PIKO.labels):
            print(CS.cLabels[i % len(CS.cLabels)] + f"{label} - x{hex(PIKO.labels[label])[2:].zfill(2).upper()}" + CS.cReset)

    print()
    print(f"{CS.cDebug}[?] --xelp or -x for xelp{CS.cReset}")
    if PIKO.error:
        print()
        print(f"{CS.cError}{PIKO.error}{CS.cReset}")
        PIKO.set_error()

    if program_running:
        print(f"Pres \"{stop_key.upper()}\" tu stop")
def get_memory_interface(start: int, end: int, mode: int = 0, highlights: dict[int, list[str]] = {}) -> None:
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
        # value: int = ba[index]
        value: int = PIO.read(index)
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
    return get_memory_interface(
        PIO.R_0,
        PIO.R_0 + PIO.REGISTERS_COUNT,
        mode = 1, # display registers in hex
        highlights = highlights
    )
def get_data_interface() -> str:    
    return get_memory_interface(
        PIO.global_address(PIO.read(PIO.R_DATA_OFFSET), PIO.DATA_SIZE, 0),
        PIO.global_address(PIO.read(PIO.R_DATA_OFFSET), PIO.DATA_SIZE, PIO.DATA_SIZE),
        mode = display_mode
    )
def get_program_interface() -> str:
    highlights: dict[int, list[str]] = {
        (global_program_address(PIO.read(PIO.R_PROGRAM_POINTER))): [CS.cHighlight]
    }
    
    for i, label in enumerate(PIKO.labels):
        label_address: int = global_program_address(PIKO.labels[label])
        if label_address not in highlights:
            highlights[label_address] = []
        highlights[label_address].append(CS.cLabels[i % len(CS.cLabels)])

    return get_memory_interface(
        global_program_address(0),
        global_program_address(0) + PIO.PROGRAM_SIZE,
        mode = 1, # print program in hex mode
        highlights = highlights
    )

def analyze_line(line: str, address: int) -> bool:
    line = textwrap.dedent(line)
    is_emulator_command: bool = line.startswith('.')
    if is_emulator_command:
        if address not in runtime_commands:
            runtime_commands[address] = []
        runtime_commands[address].append(line.removeprefix('.'))
    return not is_emulator_command
def parse_file(file_name: str, write: bool = True) -> None:
    input_keys.clear()

    file = open(file_name)
    code: str = file.read()
    file.close()

    PIKO.parse_text(code, analyze_line)

# -- CONSOLE --
def exec_command(command: str) -> None:
    global wait_time, program_running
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
        program_running = True
    elif command in ("-k", "--klir"):
        clean_mode: list[str] = ["d", "p", "l"] # default clean mode is cleaning all
        if len(args):
            clean_mode = args
        if "d" in clean_mode:
            PIO.write(PIO.R_DATA_OFFSET, 0)
            for i in range(PIO.DATA_SIZE):
                PIO.write_data(i, 0)
        if "p" in clean_mode:
            PIO.write(PIO.R_PROGRAM_OFFSET, PIKO.PROGRAM_OFFSET_DEFAULT)

            PIO.set_program_pointer(0)
            for i in range(PIO.PROGRAM_SIZE):
                PIO.write_program(0)
                PIO.increment_program_pointer()
            PIO.set_program_pointer(0)
        if "l" in clean_mode:
            PIKO.labels.clear()
    elif command in ("-e", "--eksekjut"):
        try:
            wait_time = float(args[0])
        except:
            wait_time = MIN_WAIT_TIME
        if not wait_time:
            print(f"Pres \"{stop_key.upper()}\" tu stop")
        program_running = True
    elif command in ("-p", "--pojnter"):
        skip_address: str = '-'
        address: int = 0
        if len(args):
            address_arg: str = args[0]
            if address_arg == skip_address:
                address = PIO.get_program_pointer()
            elif address_arg in PIKO.labels:
                address = PIKO.labels[address_arg]
            else:
                address = PIKO.get_value(address_arg)
            if len(args) == 2:
                PIO.write(PIO.R_PROGRAM_OFFSET, PIKO.get_value(args[1]))
        PIO.set_program_pointer(address)
    elif command in ("-s", "--sejv"):
        file_name: str = args[0]
        code: str = PIKO.program_to_piko()
        if file_name:
            file = open(file_name, "w")
            file.write(code)
            file.close()
    elif command in ("-i", "--input"):
        # ENTER_KEYCODE: int = 13
        clear_screen()
        print("Pres' kij tu bynd...")
        choosing_key: bool = True
        # key: int = -1
        key: str = ""
        while choosing_key:
            current_key: str = keyboard.read_key()
            if current_key == "enter":
                break
            # elif current_key >= 0:
            else:
                key = current_key
                clear_screen()
                print("Pres' kij tu bynd...\n")
                print(f"Key \"{key}\"")
                print("Pres' Enter tu konfirm\n")

        input_keys.append(key)
        input(f"Kij is in bit {len(input_keys) - 1}")
def exec_runtime_command(address: int) -> bool:
    for command in runtime_commands[address]:
        command_name, *args = command.split()
        if command_name == "refrew":
            refresh()
        elif command_name == "displej":
            global display_mode
            if not len(args):
                PIKO.set_error(f"Program {PIKO.format_hex(address)}: komand displej nid 1 argument - mod")
                return False
            display_mode = PIKO.get_value(args[0])
        elif command_name == "input":
            if not len(args):
                PIKO.set_error(f"Program {PIKO.format_hex(address)}: komand input nid 1 argument - kij")
                return False
            input_keys.append(args[0])
    return True

def program_update() -> None:
    global program_running
    if program_running:
        PIO.executing = True
        
        use_console_program_execution: bool = len(runtime_commands) > 0
        t1: int = time.time()
        if not use_console_program_execution:
            PIO.exec_program()
            program_running = False
        else:
            while program_running:
                program_pointer: int = PIO.get_program_pointer()

                PIO.exec_current_instruction()
                program_running = PIO.executing
                
                if PIKO.error:
                    program_running = False
                elif wait_time:
                    time.sleep(wait_time)
                
                if program_pointer in runtime_commands:
                    exec_runtime_command(program_pointer)

                # fetch key to remove it from the buffer
                # otherwise all of the pressed keys will appear at once after the program halts
                fetch_key()

                if keyboard.is_pressed(stop_key):
                    program_running = False
                else:
                    input_byte: int = 0b00000000
                    for key_code in reversed(input_keys):
                        input_byte = input_byte << 1
                        # if input_key == key_code:
                        if keyboard.is_pressed(key_code):
                            input_byte = input_byte | 0b00000001
                    try:
                        PIO.write(input_address, input_byte)
                    except Exception as e:
                        print(input_keys)
                        raise e
            runtime_commands.clear()
        t2: int = time.time()
        refresh()
        print(f"Execution time: {t2 - t1}")

def process_console_input() -> None:
    global waiting_for_console_input, ignore_input
    waiting_for_console_input = True

    instruction: str = input(">>> ")

    waiting_for_console_input = False
    if ignore_input:
        ignore_input = False
        return

    if instruction == "" or instruction.isspace():
        PIO.exec_current_instruction()
    elif instruction.startswith("-"):
        exec_command(instruction)
    else:
        _, added_label = PIKO.analyze_instruction(instruction, PIO.get_program_pointer())
        if added_label:
            return
        
        program_pointer: int = PIO.get_program_pointer()
        parse_result: bool = PIKO.parse_instruction(instruction)
        PIO.set_program_pointer(program_pointer)

        if parse_result:
            PIO.exec_current_instruction()
def interrupt_console_input() -> None:
    global ignore_input

    fetch_key() # eat the key

    ignore_input = True
    keyboard.press("enter")
def console_main() -> None:
    def move_data_offset(offset: int) -> None:
        max_blocks: int = PIO.get_memory_size() // PIO.DATA_SIZE - 2
        new_block: int = max(0, min(PIO.read(PIO.R_DATA_OFFSET) + offset, max_blocks))
        PIO.write(PIO.R_DATA_OFFSET, new_block)

        interrupt_console_input()
    def move_program_offset(offset: int) -> None:
        max_blocks: int = PIO.get_memory_size() // PIO.PROGRAM_SIZE - 2
        new_block: int = max(0, min(PIO.read(PIO.R_PROGRAM_OFFSET) + offset, max_blocks))
        PIO.write(PIO.R_PROGRAM_OFFSET, new_block)

        interrupt_console_input()

    global running

    keyboard.add_hotkey(hotkey_decr_data_offset, lambda: move_data_offset(-1))
    keyboard.add_hotkey(hotkey_incr_data_offset, lambda: move_data_offset(1))
    keyboard.add_hotkey(hotkey_decr_program_offset, lambda: move_program_offset(-1))
    keyboard.add_hotkey(hotkey_incr_program_offset, lambda: move_program_offset(1))

    while running:
        if waiting_for_console_input:
            continue
        
        refresh()

        program_update()

        process_console_input()
        
def setup() -> None:
    # set current working directory to the directory of the console file
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    PIKO.setup()

    # parse PIKO file if it was given as an argument for this Python file
    if len(sys.argv) > 1:
        global wait_time
        wait_time = MIN_WAIT_TIME
        PIKO.parse_file(sys.argv[1])
def main() -> None:
    setup()
    console_main()

if __name__ == "__main__":
    main()