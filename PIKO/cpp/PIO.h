#pragma once
#include <cstdint>
#include <limits>
#include <vector>

typedef uint8_t Byte;
typedef uint8_t BlockAddress;
typedef uint32_t MemoryAddress;
typedef uint16_t Word;

class PIO {
private:
    static const Byte _maxValue{ std::numeric_limits<Byte>::max() };
    static const Byte _lineLength{ 16 };
    static const Byte _blockSize{ _lineLength * 7 };
    const int _blocksCount{ _maxValue };
    const MemoryAddress _memorySize{ static_cast<uint32_t>(_blocksCount) * static_cast<uint32_t>(_blockSize) };
    std::vector<Byte> _memory;

    Byte ParseAddress(BlockAddress address) const;
public:
    enum class Instruction {
        skip,

        stor,
        kopi,
        tkst,

        inkr = 0x05,
        dekr,

        bito = 0x08,
        bior,
        bikr,

        qump = 0x10,

        pauz = 0xFF
    };      

    // Register references
    const Byte registersCount{ 0x10 };
    const MemoryAddress R_0               { 0x00 };
    const MemoryAddress R_1               { 0x01 };
    const MemoryAddress R_PROGRAM_POINTER { 0x02 };
    const MemoryAddress R_PROGRAM_OFFSET  { 0x03 };
    const MemoryAddress R_4               { 0x04 };
    const MemoryAddress R_DATA_OFFSET     { 0x05 };
    const MemoryAddress R_6               { 0x06 };
    const MemoryAddress R_7               { 0x07 };
    const MemoryAddress R_8               { 0x08 };
    const MemoryAddress R_9               { 0x09 };
    const MemoryAddress R_A               { 0x0A };
    const MemoryAddress R_B               { 0x0B };
    const MemoryAddress R_C               { 0x0C };
    const MemoryAddress R_D               { 0x0D };
    const MemoryAddress R_E               { 0x0E };
    const MemoryAddress R_F               { 0x0F };

    // Memory Sizes
    const Byte DATA_SIZE{ _blockSize };
    const Word PROGRAM_SIZE{ _maxValue + 1 };

    bool executing{ false };

    PIO(int blocksCount);
    
    MemoryAddress GetMemorySize() const;

    // General read/write
    MemoryAddress GlobalAddress(Byte block, Word blockSize, BlockAddress localAddress) const;
    void Write(MemoryAddress address, Byte value);
    Byte Read(MemoryAddress address) const;

    // Data read/write
    void WriteData(BlockAddress address, Byte value);
    Byte ReadData(BlockAddress address) const;

    // Program read/write
    void WriteProgram(Byte value);
    Byte ReadProgram() const;


    // Program pointer
    void SetProgramPointer(BlockAddress address);
    BlockAddress GetProgramPointer() const;
    void IncrementProgramPointer();


    void ExecInstruction(Byte instructionCode, Byte arg0, Byte arg1);
    bool ExecCurrentInstruction();
    void ExecProgram();


    // test function
    void FillMemory(Byte value);
};