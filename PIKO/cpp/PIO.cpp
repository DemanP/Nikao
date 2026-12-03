#include <PIO.h>
#include <iostream>


PIO::PIO(int blocksCount)
    : _blocksCount{ blocksCount }
    , _memorySize{ static_cast<uint32_t>(_blocksCount) * static_cast<uint32_t>(_blockSize) }
{
    _memory.resize(_memorySize);
}

MemoryAddress PIO::GetMemorySize() const {
    return _memorySize;
}

MemoryAddress PIO::GlobalAddress(Byte block, Byte blockSize, BlockAddress localAddress) const {
    return static_cast<MemoryAddress>(registersCount + block * blockSize + localAddress);
}

void PIO::Write(MemoryAddress address, Byte value) {
    _memory[address] = value;
}
Byte PIO::Read(MemoryAddress address) const {
    return _memory[address];
}

void PIO::WriteData(BlockAddress address, Byte value) {
    if ((address & 0b01110000) == 0b01110000) { // detect if writing to a register
        const MemoryAddress registerAddress{ static_cast<MemoryAddress>(address & 0b10001111) };
        Write(registerAddress, value);
        return;
    }
    Write(GlobalAddress(Read(R_DATA_OFFSET), DATA_SIZE, address), value);
}
Byte PIO::ReadData(BlockAddress address) const {
    if ((address & 0b01110000) == 0b01110000) { // detect if reading from a register
        const MemoryAddress registerAddress{ static_cast<MemoryAddress>(address & 0b10001111) };
        return Read(registerAddress);
    }
    return Read(GlobalAddress(Read(R_DATA_OFFSET), DATA_SIZE, address));
}

void PIO::SetProgramPointer(BlockAddress address) {
    if (address >= PROGRAM_SIZE) {
        Write(R_PROGRAM_POINTER, PROGRAM_SIZE - 1);
    }
    else {
        Write(R_PROGRAM_POINTER, address);
    }
}
void PIO::IncrementProgramPointer() {
    SetProgramPointer(Read(R_PROGRAM_POINTER) + 1);
}


BlockAddress PIO::ParseAddress(BlockAddress address) const {
    if ((address & 0b10000000) != 0) {
        address = address & 0b01111111;
        address = static_cast<BlockAddress>(ReadData(address));
    }
    return address;
}
void PIO::ExecInstruction(Byte instructionCode, Byte arg0, Byte arg1) {
    //if (args.size() < MIN_ARGS) {
    //    std::cout << "[C++ Debug] PIO.ExecInstruction: min instruction args is " << MIN_ARGS << ", " << args.size() << " were given" << std::endl;
    //    return;
    //}

    const BlockAddress address{ ParseAddress(arg0) };

    switch (static_cast<Instruction>(instructionCode)) {
    case Instruction::skip:
        break; // does nothing, skip is supposed to do that

    case Instruction::stor:
        WriteData(address, arg1);
        break;
    case Instruction::kopi:
        WriteData(address, ReadData(arg1));
        break;

    case Instruction::inkr:
        WriteData(address, ReadData(address) + 1);
        break;
    case Instruction::dekr:
        WriteData(address, ReadData(address) - 1);
        break;

    case Instruction::bito:
        WriteData(address, arg1 & ReadData(arg1));
        break;
    case Instruction::bior:
        WriteData(address, arg1 | ReadData(arg1));
        break;
    case Instruction::bikr:
        WriteData(address, arg1 ^ ReadData(arg1));
        break;

    case Instruction::qump:
        Write(R_PROGRAM_POINTER, address);
        break;

    case Instruction::pauz:
        // TODO: make it pauze
        break;

    default:
        printf("[C++] PIO: Unrecognized instruction {}", instructionCode);
        // TODO: make execution pauze?
        break;
    }
}
void PIO::ExecCurrentInstruction() {

}


void PIO::FillMemory(Byte value) {
    for (MemoryAddress i{}; i < _memorySize; ++i) {
        Write(i, value);
    }
}