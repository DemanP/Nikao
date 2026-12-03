import subprocess, sys, os

module_name: str = "pio"

source_dir: str = str(os.path.dirname(__file__))
print(source_dir)
build_dir: str = str(source_dir + "\\build_test")
print(build_dir)

python_exe: str = sys.executable
version: str = str(sys.version_info[0]) + str(sys.version_info[1])

pyi_save_dir: str = module_name + version
pyi_path: str = source_dir + "\\" + pyi_save_dir
print(pyi_path)


os.chdir(source_dir)
try:
    os.mkdir(pyi_save_dir)
except:
    print(f"Dir {pyi_save_dir} already exists")


subprocess.run(
    "python -m pip install --upgrade pip".split()
)

subprocess.run(
    [
        "cmake",
        "-S", source_dir,
        "-B", build_dir,
        f"-DPYTHON_VERSION={version}",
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
    "python -m pip install --upgrade mypy".split()
)

stubgen_path: str = os.path.dirname(python_exe) + "\\Scripts\\stubgen.exe"
subprocess.run(
    f"{stubgen_path} -m {module_name} -o .".split(),
    cwd = pyi_path
)