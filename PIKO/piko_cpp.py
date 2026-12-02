import os, sys
sys.path.append(os.path.dirname(__file__))

from cpp import pio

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

PIO = pio.PIO(256)

PIO.exec_instruction(0x01, 0, 20) # stor 0 20
PIO.exec_instruction(0x05, 0, 0)  # inkr 0

# program pointer should be 5 after this
PIO.set_program_pointer(3)
PIO.increment_program_pointer()
PIO.increment_program_pointer()

print_memory()