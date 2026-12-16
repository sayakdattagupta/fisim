.PHONY: all clean

CC       = arm-none-eabi-gcc
CFLAGS   = -Wall -Wextra -g -mcpu=cortex-m33 -mthumb -mfloat-abi=soft
LDSCRIPT = targets/rp2350.ld
LDFLAGS  = -nostdlib -T $(LDSCRIPT)
BUILD    = build

VERSIONS = verifypin_v0
ELFS     = $(foreach v,$(VERSIONS),$(BUILD)/$(v)_O0.elf $(BUILD)/$(v)_O2.elf)

all: $(ELFS)

$(BUILD)/%_O0.elf: targets/%.c $(LDSCRIPT) | $(BUILD)
	$(CC) $(CFLAGS) -O0 $(LDFLAGS) -o $@ $<

$(BUILD)/%_O2.elf: targets/%.c $(LDSCRIPT) | $(BUILD)
	$(CC) $(CFLAGS) -O2 $(LDFLAGS) -o $@ $<

$(BUILD):
	mkdir -p $@

clean:
	rm -rf $(BUILD)
