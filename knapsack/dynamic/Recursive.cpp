#include "knpsack.hpp"
#include "include/Benchmark.hpp"

#include <functional>
#include <unordered_map>
#include <vector>

namespace {

double knapsack(int i, int capacity, const std::vector<Item>& items, std::vector<std::unordered_map<int, double>>& memo) {
    if (i < 0 || capacity == 0) {
        return 0.0;
    }

    auto& cachedResults = memo[i];
    const auto cached = cachedResults.find(capacity);
    if (cached != cachedResults.end()) {
        return cached->second;
    }

    const double notTake = knapsack(i - 1, capacity, items, memo);
    const int weight = static_cast<int>(items[i].weight);
    double take = 0.0;
    if (weight >= 0 && weight <= capacity) {
        take = items[i].value + knapsack(i - 1, capacity - weight, items, memo);
    }

    const double bestValue = take > notTake ? take : notTake;
    cachedResults.emplace(capacity, bestValue);
    return bestValue;
}

}

KnapsackResult Recursive(KnapsackInstance instance) {
    const int capacity = static_cast<int>(instance.capacity);
    const auto& items = instance.items;
    std::vector<std::unordered_map<int, double>> memo(items.size());

    KnapsackResult result{0.0, 0.0, {}};
    if (capacity <= 0 || items.empty()) {
        return result;
    }

    result.totalValue = knapsack(static_cast<int>(items.size()) - 1, capacity, items, memo);

    int remainingCapacity = capacity;
    for (int i = static_cast<int>(items.size()) - 1; i >= 0 && remainingCapacity > 0; --i) {
        const int weight = static_cast<int>(items[i].weight);
        if (weight < 0 || weight > remainingCapacity) {
            continue;
        }

        const double notTake = knapsack(i - 1, remainingCapacity, items, memo);
        const double take = items[i].value + knapsack(i - 1, remainingCapacity - weight, items, memo);
        if (take > notTake) {
            result.selectedItems.push_back(items[i]);
            result.totalWeight += items[i].weight;
            remainingCapacity -= weight;
        }
    }

    return result;
}

int main() {
    Benchmark benchmark(Recursive);
    benchmark.executeBenchmark("Recursive");
}
