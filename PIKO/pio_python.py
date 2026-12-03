'''
This is the file for PIO emulation only.

It includes execution of instructions written in the program and ability to change both MEMORY and program data.
'''

# -- MEMORY Variables --
MAX_VALUE: int = 255
LINE_SIZE: int = 16
BLOCK_SIZE: int = LINE_SIZE * 7
MEMORY_SIZE: int = BLOCK_SIZE * (MAX_VALUE + 1)
MEMORY: bytearray = bytearray(MEMORY_SIZE)

# -- {DATA} and PROGRAM Variables --
DATA_SIZE:    int = BLOCK_SIZE
PROGRAM_SIZE: int = LINE_SIZE * 16

# -- REGISTERS --
REGISTERS_COUNT: int = 16
R_0:               int = 0x00
R_1:               int = 0x01
R_PROGRAM_POINTER: int = 0x02
R_PROGRAM_OFFSET:  int = 0x03
R_4:               int = 0x04
R_DATA_OFFSET:     int = 0x05
R_6:               int = 0x06
R_7:               int = 0x07
R_8:               int = 0x08
R_9:               int = 0x09
R_A:               int = 0x0A
R_B:               int = 0x0B
R_C:               int = 0x0C
R_D:               int = 0x0D
R_E:               int = 0x0E
R_F:               int = 0x0F


MIN_ARGS: int = 2


executing: bool = False  # TODO move to flags once flag registry is set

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


# -- GENERAL MEMORY Managament --
def get_memory_size() -> int:
    return MEMORY_SIZE
def write(address: int, value: int) -> None:
    MEMORY[address] = value
def read(address: int) -> int:
    return MEMORY[address]



# -- GENERAL Address Management --
def global_address(block: int, block_size: int, local_address: int) -> int:
    return REGISTERS_COUNT + block * block_size + local_address

# -- DATA Management --
def global_data_address(local_address: int) -> int:
    return global_address(MEMORY[R_DATA_OFFSET], DATA_SIZE, local_address)
def write_data(address: int, value: int) -> None:
    value = value % (MAX_VALUE + 1)
    if address & 0b01110000 == 0b01110000:
        address = address & 0b10001111
        MEMORY[address] = value
        return
    elif address >= DATA_SIZE:
        # set_error(f"Memori ad'res' {address} is tu big, maks memori ad'res' is {MEMORY_SIZE - 1}")
        return
    MEMORY[global_data_address(address)] = value
def read_data(address: int) -> int:
    if address & 0b01110000 == 0b01110000:
        address = address & 0b10001111
        return MEMORY[address]
    if address >= DATA_SIZE:
        # set_error(f"Memori ad'res' {address} is tu big, maks memori ad'res' is {MEMORY_SIZE - 1}")
        return 0
    return MEMORY[global_data_address(address)]



# -- Program Management --
def global_program_address(local_address: int) -> int:
    return global_address(MEMORY[R_PROGRAM_OFFSET], PROGRAM_SIZE, local_address)
def write_program(value: int) -> None:
    if value > MAX_VALUE:
        return
    elif global_program_address(MEMORY[R_PROGRAM_POINTER]) > MEMORY_SIZE:
        return
    MEMORY[global_program_address(MEMORY[R_PROGRAM_POINTER])] = value
def read_program() -> int:
    if global_program_address(MEMORY[R_PROGRAM_POINTER]) > MEMORY_SIZE:
        return  # TODO fix return
    return MEMORY[global_program_address(MEMORY[R_PROGRAM_POINTER])]


# -- REGISTERS Management
def get_program_pointer() -> int:
    return MEMORY[R_PROGRAM_POINTER]
def set_program_pointer(address: int) -> None:
    global executing
    if address >= PROGRAM_SIZE:
        executing = False
        MEMORY[R_PROGRAM_POINTER] = PROGRAM_SIZE - 1
    else:
        MEMORY[R_PROGRAM_POINTER] = address
def increment_program_pointer() -> None:
    set_program_pointer(get_program_pointer() + 1)


# -- Instruction execution --
def parse_address(address: int) -> int:
    # if address & 0b01110000 == 0b01110000: # 7_ and F_
    #     address = address & 0b10001111  # keeps registry index and index/value bit
    if address & 0b10000000 != 0:
        address = address & 0b01111111
        address = read_data(address)
    return address
# def exec_instruction(instruction_code: int, args: list[int]) -> None:
def exec_instruction(instruction_code: int, arg0: int, arg1: int) -> None:
    # store instruction
    instruction: str = instruction_names[instruction_code]
    address: int = parse_address(arg0)
    
    # if address >= DATA_SIZE:
    #     # set_error(f"Ad'res' {address} not alavd. Max ad'res' is {DATA_SIZE - 1}")
    #     return
    
    # -- Storing Data --
    if instruction == "stor":
        value: int = arg1
        write_data(address, value)
    elif instruction == "kopi":
        copy_from_address: int = parse_address(arg1)
        write_data(address, read_data(copy_from_address))

    # tkst was a temp instruction, it's removed now
    # elif instruction == "tkst":
    #     characters: list[int] = args[1:]
    #     for i in range(len(characters)):
    #         write_data(address + i, characters[i])
    
    # -- Value Manipulations --
    elif instruction == "inkr":
        write_data(address, read_data(address) + 1)
    elif instruction == "dekr":
        write_data(address, read_data(address) - 1)

    # -- Binary Operations --
    elif instruction == "bito":
        value: int = arg1
        value = read_data(address) & value
        write_data(address, value)
    elif instruction == "bior":
        value: int = arg1
        value = read_data(address) | value
        write_data(address, value)
    elif instruction == "bikr":
        value: int = arg1
        value = read_data(address) ^ value
        write_data(address, value)
    
    # -- Addresses --
    elif instruction == "qump":
        condition_address: int = parse_address(arg1)
        if not read_data(condition_address):
            MEMORY[R_PROGRAM_POINTER] = address # jump to the address

    # -- Other --
    elif instruction == "pauz":
        global executing
        executing = False
def exec_current_instruction() -> bool:
    global executing
    if get_program_pointer() + 3 >= PROGRAM_SIZE:
        executing = False
        return False
    instruction_code: int = read_program()
    increment_program_pointer()
    arg0: int = read_program()
    increment_program_pointer()
    arg1: int = read_program()
    increment_program_pointer()
    # args: list[int] = []
    # try:
    #     if instruction_names[instruction_code] == "tkst":
    #         address: int = read_program()
    #         args.append(address)
    #         increment_program_pointer()

    #         text_length: int = read_program()
    #         increment_program_pointer()
            
    #         for i in range(text_length):
    #             args.append(read_program())
    #             increment_program_pointer()
    #     else:
    #         for i in range(MIN_ARGS):
    #             args.append(read_program())
    #             increment_program_pointer()
    # except Exception as e:
    #     e.add_note(f"Program pointer: {hex(get_program_pointer())}")
    #     raise e
    
    exec_instruction(instruction_code, arg0, arg1)
    return True
def exec_program() -> None:
    global executing
    executing = True
    while executing:
        if not exec_current_instruction():
            executing = False

# test function
def fill_memory(value: int) -> None:
    for i in range(get_memory_size()):
        write(i, value)