.PHONY: all clean

CC = arm-none-eabi-gcc
CFLAGS = -Wall -Wextra -g -mcpu=cortex-m33 -mthumb -mfloat-abi=soft
BUILD = build

all:

clean:
	rm -rf $(BUILD)
