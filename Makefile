.PHONY: all clean

CC      = arm-none-eabi-gcc
CFLAGS  = -Wall -Wextra -g -mcpu=cortex-m33 -mthumb -mfloat-abi=soft
LDFLAGS = -nostdlib -T targets/rp2350.ld

all: build/verifypin_v0_O0.elf build/verifypin_v0_O2.elf

build/verifypin_v0_O0.elf: targets/verifypin_v0.c targets/rp2350.ld
	mkdir -p build
	$(CC) $(CFLAGS) -O0 $(LDFLAGS) -o build/verifypin_v0_O0.elf targets/verifypin_v0.c

build/verifypin_v0_O2.elf: targets/verifypin_v0.c targets/rp2350.ld
	mkdir -p build
	$(CC) $(CFLAGS) -O2 $(LDFLAGS) -o build/verifypin_v0_O2.elf targets/verifypin_v0.c

clean:
	rm -rf build
