#include <PIO.h>
#include <iostream>

PIO::PIO(int blocksCount_)
    : blocksCount{ blocksCount_ }
    , memorySize{ static_cast<uint32_t>(blocksCount) * static_cast<uint32_t>(blockSize) }
{
    memory.resize(memorySize);
}

void PIO::Write(Address address, Byte value) {
    memory[address] = value;
}
Byte PIO::Read(Address address) const {
    return memory[address];
}

Address PIO::GetMemorySize() const {
    return memorySize;
}



//void PIO::ExecInstruction(Byte instructionCode, const std::vector<Byte> args) {
void PIO::ExecInstruction(Byte instructionCode, Byte arg0, Byte arg1) {
    //if (args.size() < MIN_ARGS) {
    //    std::cout << "[C++ Debug] PIO.ExecInstruction: min instruction args is " << MIN_ARGS << ", " << args.size() << " were given" << std::endl;
    //    return;
    //}

    const Byte address{ arg0 };
    switch (static_cast<Instruction>(instructionCode)) {
    case Instruction::stor:
        const Byte value{ arg1 };
        Write(address, value);
        break;
    }
}