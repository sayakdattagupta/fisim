ENTRY(verify_pin)

MEMORY
{
    FLASH (rx)  : ORIGIN = 0x10000000, LENGTH = 4096K  
    RAM   (rwx) : ORIGIN = 0x20000000, LENGTH = 520K
}

SECTIONS 
{
    .text :
    {
        *(.text*)
        *(.rodata*)
        . = ALIGN(4);
    } > FLASH

    .data :
    {
        *(.data*)
    } > RAM AT> FLASH

    .bss :
    {
        *(.bss*)
        *(COMMON)
    } > RAM

}
