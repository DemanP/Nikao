import os, sys, types, typing
sys.path.append(os.path.dirname(__file__))

debug: bool = True
def debug_print(text: str = "") -> None:
    if not debug:
        return
    print(text)

def load_pyd(pyd_path: str) -> types.ModuleType:
    if os.path.exists(pyd_path):
        sys.path.insert(0, pyd_path)
        import pio
        return pio
    return None
def load_PIO(use_python: bool = False, debug_load: bool = True) -> types.ModuleType | typing.Any:
    global debug
    debug = debug_load

    if use_python:
        import pio_python
        debug_print(f"Imported PIO Python version\n")
        return pio_python

    # -- PIO loading --
    current_dir: str = os.path.dirname(__file__)
    cpp_path: str = current_dir + "\\cpp\\"
    python_version: str = str(sys.version_info[0]) + '.' + str(sys.version_info[1]) + '.' + str(sys.version_info[2])
    python_version_combined: str = '_'.join(python_version.split('.'))

    PIO = None
    BLOCKS_COUNT: int = 256
    
    try:
        assert("Will throw, this is just for syntax highlighting" == 174)
        from cpp.pio import PIO
    except:
        try:
            # STEP 2. try to load a specific python version
            dll_path: str = cpp_path + "pio" + python_version_combined
            pio: types.ModuleType = load_pyd(dll_path)
            if pio:
                PIO = pio.PIO(BLOCKS_COUNT)
                debug_print(f"PIO for Python {python_version} is loaded from {dll_path}")
            else:
                raise Exception(f"Version {python_version} is not supported")
        except Exception as e:
            # tried loading a version that doesn't exist, because it thought it found it
            debug_print(e)
            try:
                # STEP 3. try generating new PIO version
                import cpp.generate_pio as gen_pio
                gen_pio.generate_new_version()
                debug_print(f"Generated PIO for Python {python_version}")

                dll_path: str = cpp_path + "pio" + python_version_combined
                # if os.path.exists(dll_path):
                #     sys.path.insert(0, dll_path)
                #     import pio
                pio: types.ModuleType = load_pyd(dll_path)
                if pio:
                    PIO = pio.PIO(BLOCKS_COUNT)
                    debug_print(f"PIO for Python {python_version} is loaded from {dll_path}")
                else:
                    raise Exception(f"Version {python_version} is not supported")
            except:
                # STEP 4. load python version instead
                import pio_python
                PIO = pio_python
                debug_print(f"Imported PIO Python version, as .pyd is not accessible")
    debug_print()

    return PIO