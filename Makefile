CC = python3 tools/compiler.py
SRC_DIR = src
BIN_DIR = bin

SINGLE_SRCS := $(wildcard $(SRC_DIR)/*.py)
SINGLE_BINS := $(patsubst $(SRC_DIR)/%.py,$(BIN_DIR)/%.epp,$(SINGLE_SRCS))

BUNDLE_MAINS := $(wildcard $(SRC_DIR)/*/main.py)
BUNDLE_DIRS  := $(patsubst %/main.py,%,$(BUNDLE_MAINS))
BUNDLE_BINS  := $(patsubst $(SRC_DIR)/%,$(BIN_DIR)/%.epp,$(BUNDLE_DIRS))

BUNDLE_FILES := $(shell find $(BUNDLE_DIRS) -type f 2>/dev/null)

all: $(SINGLE_BINS) $(BUNDLE_BINS)

$(BIN_DIR)/%.epp: $(SRC_DIR)/%.py
	@mkdir -p $(dir $@)
	$(CC) $< -o $@

$(BIN_DIR)/%.epp: $(SRC_DIR)/% $(BUNDLE_FILES)
	@mkdir -p $(dir $@)
	$(CC) $< -o $@

clean:
	rm -rf $(BIN_DIR)/*

.PHONY: all clean
