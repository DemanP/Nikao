from cpp import pio

# test print function
def print_memory():
    line_length: int = 16
    block_size: int = line_length * 7
    for i in range(block_size):
        byte: int = PIO.read(i)
        print(f"{byte}", end = " ")
        if i % line_length == line_length - 1:
            print()

PIO = pio.PIO(256)

PIO.write(1, 174)

PIO.exec_instruction(1, 10, 20) # stor 10 20

print_memory()