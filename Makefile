CXX = g++
CXXFLAGS = -std=c++17 -Wall -Wextra -O2 -I. -Iinclude
.DEFAULT_GOAL := help

ifeq ($(OS),Windows_NT)
EXE = .exe
RUN_PREFIX =
MKDIR_BUILD = if not exist "$(BUILD_DIR)" mkdir "$(BUILD_DIR)"
CLEAN_BUILD = if exist "$(BUILD_DIR)" rmdir /S /Q "$(BUILD_DIR)"
else
EXE =
RUN_PREFIX = ./
MKDIR_BUILD = mkdir -p $(BUILD_DIR)
CLEAN_BUILD = rm -rf $(BUILD_DIR)
endif

BUILD_DIR = build
BENCHMARK_SOURCES = src/Benchmark.cpp src/DatasetLoader.cpp

ALGORITHM_BINS = \
	$(BUILD_DIR)/iterative$(EXE) \
	$(BUILD_DIR)/Recursive$(EXE) \
	$(BUILD_DIR)/IterativeDFS$(EXE) \
	$(BUILD_DIR)/RecursiveDFS$(EXE) \
	$(BUILD_DIR)/BFS$(EXE) \
	$(BUILD_DIR)/Strategy1$(EXE) \
	$(BUILD_DIR)/Strategy2$(EXE) \
	$(BUILD_DIR)/Strategy3$(EXE)

.PHONY: help all dynamic exhaustive fractional iterative Recursive IterativeDFS RecursiveDFS BFS Strategy1 Strategy2 Strategy3 clean

help:
	@echo Run one algorithm benchmark with:
	@echo   make iterative ^| Recursive ^| IterativeDFS ^| RecursiveDFS ^| BFS ^| Strategy1 ^| Strategy2 ^| Strategy3

all: $(ALGORITHM_BINS)

$(BUILD_DIR):
	$(MKDIR_BUILD)

$(BUILD_DIR)/iterative$(EXE): knapsack/dynamic/iterative.cpp $(BENCHMARK_SOURCES) | $(BUILD_DIR)
	$(CXX) $(CXXFLAGS) $^ -o $@

$(BUILD_DIR)/Recursive$(EXE): knapsack/dynamic/Recursive.cpp $(BENCHMARK_SOURCES) | $(BUILD_DIR)
	$(CXX) $(CXXFLAGS) $^ -o $@

$(BUILD_DIR)/IterativeDFS$(EXE): knapsack/Exhaustive/IterativeDFS.cpp $(BENCHMARK_SOURCES) | $(BUILD_DIR)
	$(CXX) $(CXXFLAGS) $^ -o $@

$(BUILD_DIR)/RecursiveDFS$(EXE): knapsack/Exhaustive/RecursiveDFS.cpp $(BENCHMARK_SOURCES) | $(BUILD_DIR)
	$(CXX) $(CXXFLAGS) $^ -o $@

$(BUILD_DIR)/BFS$(EXE): knapsack/Exhaustive/BFS.cpp $(BENCHMARK_SOURCES) | $(BUILD_DIR)
	$(CXX) $(CXXFLAGS) $^ -o $@

$(BUILD_DIR)/Strategy1$(EXE): FractionalKnapsack/Strategy1.cpp $(BENCHMARK_SOURCES) | $(BUILD_DIR)
	$(CXX) $(CXXFLAGS) $^ -o $@

$(BUILD_DIR)/Strategy2$(EXE): FractionalKnapsack/Strategy2.cpp $(BENCHMARK_SOURCES) | $(BUILD_DIR)
	$(CXX) $(CXXFLAGS) $^ -o $@

$(BUILD_DIR)/Strategy3$(EXE): FractionalKnapsack/Strategy3.cpp $(BENCHMARK_SOURCES) | $(BUILD_DIR)
	$(CXX) $(CXXFLAGS) $^ -o $@

iterative: $(BUILD_DIR)/iterative$(EXE)
	$(RUN_PREFIX)$(BUILD_DIR)/iterative$(EXE)

Recursive: $(BUILD_DIR)/Recursive$(EXE)
	$(RUN_PREFIX)$(BUILD_DIR)/Recursive$(EXE)

IterativeDFS: $(BUILD_DIR)/IterativeDFS$(EXE)
	$(RUN_PREFIX)$(BUILD_DIR)/IterativeDFS$(EXE)

RecursiveDFS: $(BUILD_DIR)/RecursiveDFS$(EXE)
	$(RUN_PREFIX)$(BUILD_DIR)/RecursiveDFS$(EXE)

BFS: $(BUILD_DIR)/BFS$(EXE)
	$(RUN_PREFIX)$(BUILD_DIR)/BFS$(EXE)

Strategy1: $(BUILD_DIR)/Strategy1$(EXE)
	$(RUN_PREFIX)$(BUILD_DIR)/Strategy1$(EXE)

Strategy2: $(BUILD_DIR)/Strategy2$(EXE)
	$(RUN_PREFIX)$(BUILD_DIR)/Strategy2$(EXE)

Strategy3: $(BUILD_DIR)/Strategy3$(EXE)
	$(RUN_PREFIX)$(BUILD_DIR)/Strategy3$(EXE)

dynamic: $(BUILD_DIR)/iterative$(EXE) $(BUILD_DIR)/Recursive$(EXE)
exhaustive: $(BUILD_DIR)/IterativeDFS$(EXE) $(BUILD_DIR)/RecursiveDFS$(EXE) $(BUILD_DIR)/BFS$(EXE)
fractional: $(BUILD_DIR)/Strategy1$(EXE) $(BUILD_DIR)/Strategy2$(EXE) $(BUILD_DIR)/Strategy3$(EXE)

clean:
	$(CLEAN_BUILD)
