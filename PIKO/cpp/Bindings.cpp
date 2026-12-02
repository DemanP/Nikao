#include <pybind11/pybind11.h>
#include <PIO.h>
//#include <Player.h>

namespace py = pybind11;

PYBIND11_MODULE(pio, m) {
	py::class_<PIO>(m, "PIO")
		.def(py::init<int>(), py::arg("blocks_count"))
		.def("write", &PIO::Write, py::arg("address"), py::arg("value"))
		.def("read", &PIO::Read, py::arg("address"))
		.def("get_memory_size", &PIO::GetMemorySize)
		//.def("exec_instruction", &PIO::ExecInstruction, py::arg("instruction_code"), py::arg("args"))
		.def("exec_instruction", &PIO::ExecInstruction, py::arg("instruction_code"), py::arg("arg0"), py::arg("arg1"))
	;
}