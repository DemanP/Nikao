# Suggestions

[+] - suggestion was completed
[*] - WIP

## PIO suggestions

[+] Copy block - takes 1 argument. Copies from target memory (data) block to the current memory (data) block.

[+] Transfer - jump that also changes the code offset.

[*] Logical operations - take (not uses only 1) 2 datapointer values, do logical operations on them, save result to first datapointer. Never working with constants.

Interrupt (outside command) - if at any point registry _8 is not x00, program stops before doing next function, and [looks what to do depending on value received] doesn't do anything, because no interruption table stuff implemented yet.

Skipuntil [value] - pointer ignores all commands until it points at the specified value. After that, it executes further commands, starting from the next cell after found value.

## PIKO Tkinter

Initialisation parameters - upon pressing "launch", it will automatically reset program to the initial parameters. Initial parameters include: all registers.

Memory block setups (by line).

Free mode / testing mode - in free mode, no limits on what the code would do apply. In testing mode, some values may be protected, and the program execution will be tracked.

Testing / protected mode, for each test setup:

- Set initial values.
- Memory protection - inaccessible (default for all non-initial blocks) [will error if data offset is on that block at any point of time], read-only, full access (default for the initial blocks of both data and code), code-access (can be edited while in coding phase, upon execution sets to read-only unless specified otherwise).
- target setup - checks memory blocks for correct value setups, and checks registers for correct ending sequence, and also checks for errors during execution. Can be set to strict (will check all non-code blocks for changes, and return error if they were modified at any point during execution); or lenient (will only check for correct final result).
- testing output - hidden (will hide tests initialisation parameters and targets, and just say that test was wrong); partial [parameters] (will only show parameters); full (will not limit overview of what happened).
