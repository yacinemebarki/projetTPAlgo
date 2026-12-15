
#include <algorithm>
#include "knpsack.hpp"
#include "include/Benchmark.hpp"

KnapsackResult Strategy1(KnapsackInstance instance) {
    std::sort(instance.items.begin(), instance.items.end(),
        [](const Item& a, const Item& b) {
            return a.value > b.value;
        });

    double remainingCapacity = instance.capacity;
    double totalValue = 0.0;
    std::vector<Item> selectedItems;

    for (Item item : instance.items) {
        if (remainingCapacity <= 1e-9) {
            break;
        }

        if (item.weight <= remainingCapacity) {
            // Take the whole item
            selectedItems.push_back(item);
            remainingCapacity -= item.weight;
            totalValue += item.value;
        } else {
            // Take only the fraction that fits
            item.fraction = remainingCapacity / item.weight;
            selectedItems.push_back(item);
            totalValue += item.value * item.fraction;
            remainingCapacity = 0.0;
        }
    }

    KnapsackResult result;
    result.totalValue = totalValue;
    result.totalWeight = instance.capacity - remainingCapacity;
    result.selectedItems = selectedItems;

    return result;
}

int main() {
    Benchmark benchmark(Strategy1);
    benchmark.executeBenchmark("Strategy1");
}
