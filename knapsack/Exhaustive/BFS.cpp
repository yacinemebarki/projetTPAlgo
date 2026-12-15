
#include "../../knpsack.hpp"
#include "../../include/Benchmark.hpp"
#include <queue>
#include <vector>

struct BFSNode {
    std::size_t index;
    double weight;
    double value;
    std::vector<Item> selected;
};

KnapsackResult solveBFS(const KnapsackInstance& instance) {

    std::queue<BFSNode> q;

    KnapsackResult best;
    best.totalValue = 0;
    best.totalWeight = 0;

    BFSNode start;
    start.index = 0;
    start.weight = 0;
    start.value = 0;

    q.push(start);

    while (!q.empty()) {

        BFSNode current = q.front();
        q.pop();

        if (current.value > best.totalValue) {
            best.totalValue = current.value;
            best.totalWeight = current.weight;
            best.selectedItems = current.selected;
        }

        if (current.index == instance.items.size()) {
            continue;
        }

        // Exclude item
        BFSNode exclude = current;
        exclude.index++;
        q.push(exclude);

        // Include item
        Item item = instance.items[current.index];

        if (current.weight + item.weight <= instance.capacity) {

            BFSNode include = current;
            include.index++;
            include.weight += item.weight;
            include.value += item.value;
            include.selected.push_back(item);
            q.push(include);
        }
    }

    return best;
}

int main() {
    Benchmark benchmark(solveBFS);
    benchmark.executeBenchmark("BFS");
}
