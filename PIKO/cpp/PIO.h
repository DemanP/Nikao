#pragma once
#include <cstdint>
#include <limits>
#include <vector>

typedef uint8_t Byte;
typedef uint32_t Address;

constexpr Byte MIN_ARGS{ 2 };

class PIO {
private:
    static const Byte maxValue{ std::numeric_limits<Byte>::max() };
    static const Byte lineLength{ 16 };
    static const Byte blockSize{ lineLength * 7 };
    const int blocksCount{ maxValue };
    const Address memorySize{ static_cast<uint32_t>(blocksCount) * static_cast<uint32_t>(blockSize) };
    std::vector<Byte> memory;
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

    PIO(int blocksCount_);
    void Write(Address address, Byte value);
    Byte Read(Address address) const;

    Address GetMemorySize() const;

    //void ExecInstruction(Byte instructionCode, const std::vector<Byte> args);
    void ExecInstruction(Byte instructionCode, Byte arg0, Byte arg1);
};