import subprocess, sys, os

source_dir: str = str(os.path.dirname(__file__))
build_dir: str = str(source_dir + "\\build_test")

python_exe: str = sys.executable

subprocess.run(
    [
        "pip", "install", "cmake"
    ]
)

subprocess.run(
    [
        "cmake",
        "-S", source_dir,
        "-B", build_dir,
        f"-DPython_EXECUTABLE={python_exe}",
        f"-DPython3_EXECUTABLE={python_exe}",
        f"-DPYTHON_EXECUTABLE={python_exe}",
    ],
    check=True
)
subprocess.run(
    ["cmake", "--build", build_dir],
    check=True,
)


subprocess.run(
    [
        "pip", "install", "mypy"
    ]
)
subprocess.run(
    [
        "stubgen",
        "-m",
        "pio",
        "-o",
        source_dir
    ]
)