#include "../knpsack.hpp"
#include "include/Benchmark.hpp"
#include <algorithm>

KnapsackResult Strategy2(KnapsackInstance instance) {
    std::stable_sort(instance.items.begin(), instance.items.end(),
        [](const Item& a, const Item& b) {
            if (a.weight != b.weight) {
                return a.weight < b.weight;
            }
            return a.value > b.value;
        });

    KnapsackResult result;
    result.totalValue = 0.0;
    result.totalWeight = 0.0;

    for (Item& item : instance.items) {
        if (result.totalWeight >= instance.capacity) {
            break;
        }

        if (item.weight <= instance.capacity - result.totalWeight) {
            item.fraction = 1.0;
            result.totalWeight += item.weight;
            result.totalValue += item.value;
        } else {
            item.fraction =
                (instance.capacity - result.totalWeight) / item.weight;
            result.totalValue += item.value * item.fraction;
            result.totalWeight = instance.capacity;
        }

        result.selectedItems.push_back(item);
    }

    return result;
}

int main() {
    Benchmark benchmark(Strategy2);
    benchmark.executeBenchmark("Strategy2");
}