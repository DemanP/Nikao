import os, sys
sys.path.append(os.path.dirname(__file__))

current_dir: str = os.path.dirname(__file__)
python_version: float = float(str(sys.version_info[0]) + '.' + str(sys.version_info[1]))
python_version_str: str = str(sys.version_info[0]) + str(sys.version_info[1])
try:
    pio_dlls_path: str = current_dir + "\\cpp\\"
    dll_path: str = pio_dlls_path + "pio" + python_version_str
    if os.path.exists(dll_path):
        exec(f"from cpp.pio{python_version_str} import pio")
        print(f"PIO for Python {python_version} is loaded from {dll_path}\n")
    else:
        print(f"Version {python_version} is not supported")
except Exception as e:
    print(e)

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