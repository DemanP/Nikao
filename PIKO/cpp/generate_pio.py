import subprocess, sys, os

def generate_new_version() -> None:
    module_name: str = "pio"

    python_exe: str = sys.executable
    print(f"Using python executable {python_exe}\n")

    python_version: str = str(sys.version_info[0]) + '.' + str(sys.version_info[1]) + '.' + str(sys.version_info[2])
    python_version_combined: str = '_'.join(python_version.split('.'))

    source_dir: str = str(os.path.dirname(__file__))
    print(f"Source dir: {source_dir}")
    build_dir: str = str(source_dir + "\\build_test")
    print(f"Build dir: {build_dir}")

    pyi_save_dir: str = module_name + python_version_combined
    pyi_path: str = source_dir + "\\" + pyi_save_dir
    print(f"Pyi will be stored at dir: {pyi_path}")


    os.chdir(source_dir)
    try:
        os.mkdir(pyi_save_dir)
    except:
        print(f"Dir {pyi_save_dir} already exists")


    print("Upgrading pip...")
    subprocess.run(
        f"{python_exe} -m pip install --upgrade pip".split()
    )

    subprocess.run(
        [
            "cmake",
            "-S", source_dir,
            "-B", build_dir,
            f"-DFULL_PY_MODULE_NAME={pyi_save_dir}",
            f"-DPython_EXECUTABLE={python_exe}",
            f"-DPython3_EXECUTABLE={python_exe}",
            f"-DPYTHON_EXECUTABLE={python_exe}",
        ],
        check=True
    )
    subprocess.run(
        ["cmake", "--build", build_dir, "--config", "Release"],
        check=True,
    )



    print()
    print("--Stubgen--")
    os.chdir(pyi_path)

    subprocess.run(
        f"{python_exe} -m pip install --upgrade mypy".split()
    )

    stubgen_path: str = os.path.dirname(python_exe) + "\\Scripts\\stubgen.exe"
    if not os.path.isfile(stubgen_path):
        stubgen_path = os.path.dirname(python_exe) + "\\stubgen.exe"
    print(f"Stubgen at: {stubgen_path}")
    subprocess.run(
        f"{stubgen_path} -m {module_name} -o .".split(),
        cwd = pyi_path
    )

if __name__ == "__main__":
    generate_new_version()