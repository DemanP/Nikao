#include <pybind11/pybind11.h>
#include <PIO.h>

namespace py = pybind11;

PYBIND11_MODULE(pio, m) {
	py::class_<PIO>(m, "PIO")
		.def(py::init<int>(), py::arg("blocks_count"))
		
		// memory
		.def("global_address", &PIO::GlobalAddress, py::arg("block"), py::arg("block_size"), py::arg("local_address"))
		.def("get_memory_size", &PIO::GetMemorySize)
		.def("write", &PIO::Write, py::arg("address"), py::arg("value"))
		.def("read", &PIO::Read, py::arg("address"))

		// data read/write
		.def("write_data", &PIO::WriteData, py::arg("address"), py::arg("value"))
		.def("read_data", &PIO::ReadData, py::arg("address"))

		// program read/write
		.def("write_program", &PIO::WriteProgram, py::arg("value"))
		.def("read_program", &PIO::ReadProgram)

		// program pointer
		.def("set_program_pointer", &PIO::SetProgramPointer, py::arg("address"))
		.def("get_program_pointer", &PIO::GetProgramPointer)
		.def("increment_program_pointer", &PIO::IncrementProgramPointer)

		// inctructions
		.def("exec_instruction", &PIO::ExecInstruction, py::arg("instruction_code"), py::arg("arg0"), py::arg("arg1"))
		.def("exec_current_instruction", &PIO::ExecCurrentInstruction)
		.def("exec_program", &PIO::ExecProgram)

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
		.def_readonly("R_A", &PIO::R_A)
		.def_readonly("R_B", &PIO::R_B)
		.def_readonly("R_C", &PIO::R_C)
		.def_readonly("R_D", &PIO::R_D)
		.def_readonly("R_E", &PIO::R_E)
		.def_readonly("R_F", &PIO::R_F)

		// sizes
		.def_readonly("DATA_SIZE", &PIO::DATA_SIZE)
		.def_readonly("PROGRAM_SIZE", &PIO::PROGRAM_SIZE)


		.def_readwrite("executing", &PIO::executing)


		.def("fill_memory", &PIO::FillMemory, py::arg("value"))
	;
}