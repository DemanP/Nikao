# 1. If .pyd (compiled/DLL version) of PIO is prefered, set use_python to False (it's also False by default).
#    If you need to frequently directly read/write into memory, it will execute faster in Python version
# 2. If Python version of PIO is needed, it's prefered to set use_python to True,
#    as pio_loader will try to load the .pyd file first, even generate a new one if none exist,
#    and only if it fails loading and generating, it will load Python version
from pio_loader import load_PIO
PIO = load_PIO()


import time

# test print function
def print_memory():
    line_length: int = 16
    block_size: int = line_length * 7

    # start: int = PIO.REGISTERS_COUNT
    start: int = 0
    end: int = start + block_size
    for i in range(start, end):
        byte: int = PIO.read(i)
        print(f"{byte}", end = " ")
        if i % line_length == line_length - 1:
            print()

# PIO.exec_instruction(0x01, 0, 20) # stor 0 20
# PIO.exec_instruction(0x05, 0, 0)  # inkr 0

# # program pointer should be 5 after this
# PIO.set_program_pointer(3)
# PIO.increment_program_pointer()
# PIO.increment_program_pointer()

t1: int = time.time()
PIO.fill_memory(174)
t2: int = time.time()

print(t2-t1)
print()

print_memory()