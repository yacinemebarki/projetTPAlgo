#pragma once
#include <array>
#include <iostream>
#include <vector>
#include <string>
#include "knpsack.hpp"

class DatasetLoader{
    public:
        std::vector<Item> loadItems(int n, std::string instanceId);
        std::vector<KnapsackInstance> loadInstances(const int n);
        const std::vector<KnapsackInstance>& loadAllInstances();
        const std::array<int, 15> itemCounts{10, 20, 30, 50, 75, 100, 150, 250, 400, 650, 1000, 1600, 2500, 4000, 10000};    
    private:
        std::vector<KnapsackInstance> allInstances;
        static std::string buildPath(int n, const std::string& prefix);
};