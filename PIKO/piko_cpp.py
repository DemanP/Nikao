# 1. If .pyd (compiled/DLL version) of PIO is prefered, set use_python to False (it's also False by default).
#    If you need to frequently directly read/write into memory, it will execute faster in Python version
# 2. If Python version of PIO is needed, it's prefered to set use_python to True,
#    as pio_loader will try to load the .pyd file first, even generate a new one if none exist,
#    and only if it fails loading and generating, it will load Python version
from pio_loader import load_PIO
PIO = load_PIO(False)


import time

# test print function
def print_data():
    line_length: int = 16
    block_size: int = line_length * 7

    start: int = PIO.global_address(PIO.read(PIO.R_DATA_OFFSET), block_size, 0)
    end: int = start + block_size
    for i in range(start, end):
        byte: int = PIO.read(i)
        print(f"{byte}", end = " ")
        if i % line_length == line_length - 1:
            print()
def print_program():
    line_length: int = 16
    block_size: int = 255

    start: int = PIO.global_address(PIO.read(PIO.R_PROGRAM_OFFSET), block_size, 0)
    end: int = start + block_size
    i: int = 0
    for address in range(start, end):
        byte: int = PIO.read(address)
        print(f"{byte}", end = " ")
        if i % line_length == line_length - 1:
            print()
        i += 1

# PIO.exec_instruction(0x01, 0, 20) # stor 0 20
# PIO.exec_instruction(0x05, 0, 0)  # inkr 0

# # program pointer should be 5 after this
# PIO.set_program_pointer(3)
# PIO.increment_program_pointer()
# PIO.increment_program_pointer()
def get_value(code: str) -> int:
    HEX_SYMBOL: str = 'x'
    if code.startswith(HEX_SYMBOL):
        code = code.removeprefix(HEX_SYMBOL)
        return int(code, 16)
    return int(code)
codes: list[int] = list(map(get_value, "x01 x6F x00 x01 xEF x40 x05 x6F x00 x10 x03 x5F xFF x00 x00".split()))
PIO.write(PIO.R_PROGRAM_OFFSET, 5)
for c in codes:
    PIO.write_program(c)
    PIO.increment_program_pointer()
PIO.set_program_pointer(0)
print_program()

t1: int = time.time()
PIO.exec_program()
t2: int = time.time()

print()
print(t2-t1)
print()

print_data()

# Python: 0.001157999038696289
# .pyd: 7.62939453125e-06