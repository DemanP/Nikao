#include <pybind11/pybind11.h>
#include <PIO.h>

namespace py = pybind11;

PYBIND11_MODULE(pio, m) {
	py::class_<PIO>(m, "PIO")
		.def(py::init<int>(), py::arg("blocks_count"))
		
		// memory
		.def("get_memory_size", &PIO::GetMemorySize)
		.def("write", &PIO::Write, py::arg("address"), py::arg("value"))
		.def("read", &PIO::Read, py::arg("address"))

		// data read/write
		.def("write_data", &PIO::WriteData, py::arg("address"), py::arg("value"))
		.def("read_data", &PIO::ReadData, py::arg("address"))

		// program pointer
		.def("set_program_pointer", &PIO::SetProgramPointer, py::arg("address"))
		.def("increment_program_pointer", &PIO::IncrementProgramPointer)

		// inctructions
		.def("exec_instruction", &PIO::ExecInstruction, py::arg("instruction_code"), py::arg("arg0"), py::arg("arg1"))

		// registers
		.def_readonly("REGISTERS_COUNT", &PIO::registersCount)
		.def_readonly("R_0", &PIO::R_0)
		.def_readonly("R_1", &PIO::R_1)
		.def_readonly("R_PROGRAM_POINTER", &PIO::R_PROGRAM_POINTER)
		.def_readonly("R_PROGRAM_OFFSET", &PIO::R_PROGRAM_OFFSET)
		.def_readonly("R_4", &PIO::R_4)
		.def_readonly("R_DATA_OFFSET", &PIO::R_DATA_OFFSET)
		.def_readonly("R_6", &PIO::R_6)
		.def_readonly("R_7", &PIO::R_7)
		.def_readonly("R_8", &PIO::R_8)
		.def_readonly("R_9", &PIO::R_9)
		.def_readonly("R_10", &PIO::R_10)
		.def_readonly("R_11", &PIO::R_11)
		.def_readonly("R_12", &PIO::R_12)
		.def_readonly("R_13", &PIO::R_13)
		.def_readonly("R_14", &PIO::R_14)
		.def_readonly("R_15", &PIO::R_15)

		.def("fill_memory", &PIO::FillMemory, py::arg("value"))
	;
}