'''
This is the file for PIO emulation only.

It includes execution of instructions written in the program and ability to change both MEMORY and program data.
'''

# -- MEMORY Variables --
MAX_VALUE: int = 255
LINE_SIZE: int = 16
BLOCK_SIZE: int = LINE_SIZE * 16
BLOCKS_COUNT: int = MAX_VALUE + 1
MEMORY_SIZE: int = BLOCK_SIZE * BLOCKS_COUNT
MEMORY: bytearray = bytearray(MEMORY_SIZE)

# -- DATA and PROGRAM Variables --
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
MAX_ARGS: int = 2


executing: bool = False  # TODO: move to flags once flag registry is set

instruction_names: dict[int, str] = {
    0x00: "skip",

    0x01: "stor",
    0x02: "kopi",

    0x03: "kpbl",

    # arithmetic operators
    0x05: "inkr",
    0x06: "dekr",
    0x07: "adst",
    0x08: "sbst",

    # binary operators
    0x0A: "bito", # binary and
    0x0B: "bior", # binary or
    0x0C: "bikr", # binary xor
    
    0x10: "qump",
    0x11: "trns",

    0x20: "regi_rv", # store a value to a register
    0x21: "regi_ar", # store to an address from a register
    0x22: "regi_rr", # copy to a register from a register
    
    0xFF: "pauz"
}
instruction_codes: dict[str, int] = {}
for i in instruction_names:
    instruction_codes[instruction_names[i]] = i
unmoddable_instruction_codes: str = [0xFF]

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
    # if address & 0b01110000 == 0b01110000:
    #     address = address & 0b10001111
    #     MEMORY[address] = value
    #     return
    MEMORY[global_data_address(address)] = value
def read_data(address: int) -> int:
    # if address & 0b01110000 == 0b01110000:
    #     address = address & 0b10001111
    #     return MEMORY[address]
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
    if address & 0b10000000 != 0:
        address = address & 0b01111111
        address = read_data(address)
    return address
def get_instruction_mode(instruction_code: int) -> int:
    # Bits from the mode indicate which argument is literal and which is reference:
    # 0 - default, arguemnt is a literal
    # 1 - argument is a reference, meaning it will use the value from the 
    MAX_ARGS: int = 2
    BITS_COUNT: int = 8
    bit_shift_count: int = BITS_COUNT - MAX_ARGS
    return instruction_code >> bit_shift_count

def exec_instruction(instruction_code: int, arg0_original: int, arg1_original: int) -> None:
    global executing

    arg0: int = arg0_original
    arg1: int = arg1_original
    # determine referencing mode and change the arguments
    if instruction_code not in unmoddable_instruction_codes:
        instruction_mode: int = get_instruction_mode(instruction_code)
        instruction_code = instruction_code & 0b00111111 # removes the mode from the code
        
        if instruction_mode & 0b00000001 != 0:
            arg0 = read_data(arg0)
        if instruction_mode & 0b00000010 != 0:
            arg1 = read_data(arg1)

    if instruction_code not in instruction_names:
        executing = False
        return
    
    instruction: str = instruction_names[instruction_code]
    
    address: int = arg0
    
    # -- Storing Data --
    if instruction == "stor":
        value: int = arg1
        write_data(address, value)
    elif instruction == "kopi":
        copy_from_address: int = arg1
        write_data(address, read_data(copy_from_address))

    elif instruction == "kpbl":
        for i in range(DATA_SIZE):
            write(
                global_address(address, DATA_SIZE, i),
                read_data(i)
            )

    # -- Special register commands --
    elif instruction == "regi_rv":
        address = arg0_original
        value: int = arg1
        if instruction_mode & 0b00000010 != 0:
            value = read_data(arg1_original)
        if instruction_mode & 0b00000001 != 0:
            address = read(arg0_original)
            write_data(address, value)
        else:
            write(address, value)
    elif instruction == "regi_ar":
        if instruction_mode & 0b00000001 != 0:
            address = read_data(arg0_original)
        value: int = arg1_original
        if instruction_mode & 0b00000010 != 0:
            value = read(value)
        write_data(address, value)
    elif instruction == "regi_rr":
        write(address, value)
    
    # -- Arithmetic Operations --
    elif instruction == "inkr":
        write_data(address, read_data(address) + 1)
    elif instruction == "dekr":
        write_data(address, read_data(address) - 1)
    elif instruction == "adst":
        write_data(address, read_data(address) + arg1)
    elif instruction == "sbst":
        write_data(address, read_data(address) - arg1)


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
        condition_address: int = arg1
        if not read_data(condition_address):
            set_program_pointer(address) # jump to the address
    elif instruction == "trns":
        MEMORY[R_PROGRAM_OFFSET] = address # transfer to a different code block
        set_program_pointer(arg1) # jump to the address

    # -- Other --
    elif instruction == "pauz":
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