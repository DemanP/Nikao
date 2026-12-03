# PIKO DOC

## ENGLISH Doc

```txt
Emulation commands:
-x | --xelp                         - print help info
--                                  - exit
-d | --displej <mod>                - change display mode (0 - decimal, 1 - hex, 2 - text)
    Example: -d 2
-e | --eksekjut <wait time>         - execute program until pauz (instruction); wait time is in seconds
-f | --fyl
    <file name> <wait time> <flags> - execute a file; wait time is in seconds
    Flags:
        -w  = show file contents/instructions
    Example: -f test.piko 1
-k | --klir <modes>                 - clear
    Modes:
        -k    = clear all
        -k d  = clear data
        -k p  = clear program
        -k l  = clear labels
    Example: -k d l <= clear data and labels
-p | --pojnt <program address>      - move program pointer to program address
    Examples:
        -p xAE
        -p label  <= move to label

Note: press Enter on an empty line to contine execution

Runtime commands (used inside PIKO code to configure emulator or use it's features):
.displej <mode> - set display mode
.input <key> - add input key (inputs are written as bits into register F)
.refrew - refresh the console interface

-- PIKO --
PIKO instructions:
skip                                        = empty instruction that just skips itself, including the 2 unused arguments!!! (so 3 bytes in total)

stor <address> <value>                      = store value in the address
    Example: stor 0 174
kopi <copy to address> <copy from address>  = copy value from one addres to another
    Example: kopi x00 x7F  ! copies from register F into x00
kpbl <copy to block> <copy from block>  = copy all values from one data block to another
    Example: kpbl 0 3  ! copies everything from data block 0 to data block 3

inkr <address>                              = increment value in the address
    Example: inkr 0
    174 in address 0 => 175 in address 0
dekr <address>                              = decrement value in the address
    Example: dekr 0
    174 in address 0 => 173 in address 0
adst <address> <value>                      = add the given value to the value in the address and save the result into the same address
    Example: adst x10 112
    62 in address x10 => 62 + 112 = 174 => 174 in address x10
sbst <address> <value>                      = subtract the given value from the value in the address and save the result into the same address
    Example: adst x10 112
    174 in address x10 => 174 - 112 = 62 => 62 in address x10

bito <address> <value>                      = binary and the value in the address with the given value and store into the address
    Example: bito x00 b00000111
    b10110101 in x00 => b00000101 in x00
bior <address> <value>                      = binary or the value in the address with the given value and store into the address
    Example: bior x00 b00000011
    b11110000 in x00 => b11110011 in x00
bikr <address> <value>                      = binary xor the value in the address with the given value and store into the address
    Example: bikr x00 b00000001
    b11111111 in x00 => b11111110 in x00

qump <program address> <condition address>  = jump to address (move program pointer) if value in condition address is 0
    Example: qump x03 x00
    0 in x00 => jumps to x03 | 174 in x00 => doesn't jump to x03, does nothing instead
    *Note: use program interface to get the address or just use labels
trns <program block> <program address>      = transfer to the given program block(change program offset) and jump to address(move program pointer)
    Example: trns x02 x10
    Block x00, pointer xAE => Block x02, pointer x10
    *Note: 

pauz                                        = pause (halt) the instructions execution

PIKO additional info:
- Use ! symbol for comments.
- Use #<address> to read value (aka use the value from the address).
    Example: stor #0 174
    62 in address 0 => stor 62 174
- Addresses x7_ are for the registers (xF_ are to use value in the register instead, but it's suggested to use #x7_ instead).
```

## NIKAONGO Doc

```txt
Emulejwn ty komand:
-x | --xelp                         - print xelp info
--                                  - eksit
-d | --displej <mod>                - cenq displej mod (0 - dehimal, 1 - xeks, 2 - tekst)
    Eksampl: -d 2
-e | --eksekjut <vejt tym>          - eksekjut program antil pauz; vejt tym is ty sekond
-f | --fyl
    <fyl nejm> <vejt tym> <ty fleg> - wryt ty isntrackwn from e fyl to eksekjut kivi; vejt tym is ty sekond
    Ty fleg:
        -w  = wov fyl ty instrakwn
    Eksampl: -f test.piko 1 -w
-k | --klir <ty mod>                - klir
    Ty mod:
        -k   = klir ol
        -k d = klir data
        -k p = klir program
        -k l = klir ty lejbel
    Eksampl: -k m l <= klir memori to ty lejbel
-p | --pojnt <program ad'res'>      - muv program pojnter tu program ad'res'
    Ty eksampl:
        -p xAE
        -p lejbl  <= muv tu lejbl


PIKO ty instrakwn:
stor <ad'res'> <valju>                    = stor valju in ad'res'
    Eksampl: stor 0 174
tkst <ad'res'> <tekst>                    = stor tekst in ad'res'
    Eksampl: tkst 0 Xelo vorld!

inkr <ad'res'>                            = inkrement valju in ad'res'
    Eksampl: inkr 0
    174 in ad'res' 0 => 175 in ad'res' 0
ksor <ad'res'> <valju>                    = ekslusiv or bitvin valju in ad'res' to valju to stor in ad'res'

qump <program ad'res'> <koniwn ad'res'>   = qump tu ad'res' if valji in kondiwn ad'res' is 0
    Eksampl: qump 3
    Nout: jus program kao tu get ad'res'

pauz                                      = pauz ty instrakwn

Jus ! simbol for ty kom'ent.
Jus #<ad'res'> tu rid valju.
    Eksampl: stor #0 174
    62 in ad'res' 0 => stor 62 174
```
