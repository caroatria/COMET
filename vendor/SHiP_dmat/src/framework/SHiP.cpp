#include "SHiP.hpp"

#include <framework/tree_construction/tree_construction.hpp>
#include <pch.hpp>

#include <armadillo>  

#include <variant>


SHiP::SHiP(std::vector<std::vector<double>>& data,
           UltrametricTreeType tree_type,
           long long power,
           PartitioningMethod partitioning_method,
           const std::unordered_map<std::string, std::string>& config) : data(data), datm(), tree_type(tree_type), power(power), partitioning_method(partitioning_method), config(config), from_dmat(false) {
    auto [tree, tree_construction_runtime] = measure_runtime<std::chrono::microseconds>(
        [this, &data]() {
            return this->construct_base_tree(data);
        });
    this->tree_construction_runtime[0] = tree_construction_runtime;
    trees.emplace(0, tree);

    this->data_size = data.size();

    return;
}


// Distance matrix constructor
SHiP::SHiP( arma::mat& distance_matrix,
           UltrametricTreeType tree_type,
           long long power,
           PartitioningMethod partitioning_method,
           const std::unordered_map<std::string, std::string>& config)
    : data(), datm(distance_matrix), tree_type(tree_type), power(power), partitioning_method(partitioning_method), config(config), from_dmat(true)
{
    auto [tree, tree_construction_runtime] = measure_runtime<std::chrono::microseconds>(
        [this, &distance_matrix]() {
            return this->construct_base_tree_from_dmat(distance_matrix);
        });

    std::cout << "SHiP distance matrix constructor finished!" << std::endl;

    this->tree_construction_runtime[0] = tree_construction_runtime;
    trees.emplace(0, tree);

    this->data_size = distance_matrix.n_rows;
}


std::shared_ptr<Tree> SHiP::construct_base_tree_from_dmat(arma::mat& dmat) {
    UltrametricTree ultrametricTree = constructUltrametricTreeFromDistanceMatrix(dmat, this->tree_type, this->config);
    std::shared_ptr<Node> root = convertUltrametricTreeNodeToNode(ultrametricTree.root);

    auto tree = std::make_shared<Tree>(
        root,
        dmat,
        ultrametricTree.tree_type,
        0,
        ultrametricTree.config
    );


    this->tree_type = tree->tree_type;
    this->config = tree->config;

    return tree;
}


 

// Methods
void SHiP::fit(std::optional<long long> power, std::optional<PartitioningMethod> partitioning_method, const std::unordered_map<std::string, std::string>& config) {
    if (power.has_value()) {
        this->power = power.value();
    }
    if (partitioning_method.has_value()) {
        this->partitioning_method = partitioning_method.value();
    }
    this->config.insert(config.begin(), config.end());

    long long tree_construction_runtime_sum_previously = 0;
    for (auto const& [key, runtime] : this->tree_construction_runtime) {
        tree_construction_runtime_sum_previously += runtime;
    }

    auto [labels, partitioning_runtime] = measure_runtime<std::chrono::microseconds>(
        [this]() {
            return this->partitioning();
        });
    this->labels_ = labels;

    long long tree_construction_runtime_sum_after = 0;
    for (auto const& [key, runtime] : this->tree_construction_runtime) {
        tree_construction_runtime_sum_after += runtime;
    }

    long long additional_tree_constructions_runtime = tree_construction_runtime_sum_after - tree_construction_runtime_sum_previously;
    this->partitioning_runtime = partitioning_runtime - additional_tree_constructions_runtime;
}

std::vector<long long> SHiP::fit_predict(std::optional<long long> power, std::optional<PartitioningMethod> partitioning_method, const std::unordered_map<std::string, std::string>& config) {
    this->fit(power, partitioning_method, config);
    return this->labels_;
}


// Build tree for given `tree_type`
std::shared_ptr<Tree> SHiP::construct_base_tree(std::vector<std::vector<double>>& data) {
    UltrametricTree ultrametricTree = constructUltrametricTree(data, this->tree_type, this->config);
    std::shared_ptr<Node> root = convertUltrametricTreeNodeToNode(ultrametricTree.root);
    auto tree = std::make_shared<Tree>(root, data, ultrametricTree.tree_type, 0, ultrametricTree.config);
    this->tree_type = tree->tree_type;
    this->config = tree->config;
    return tree;
}


std::shared_ptr<Tree> SHiP::get_tree(long long power) {


    auto it = this->trees.find(power);
    if (it != this->trees.end()) {
        return it->second;
    }

    if (power == 0) {
        LOG_ERROR << "Base tree has not been constructed.";
        throw std::runtime_error("Base tree not found.");
    } else {


        std::shared_ptr<Tree> tree;
        long long tree_construction_runtime;

        if (!this->from_dmat) {
            std::cout << "Compute tree from data..." << std::endl;

            std::tie(tree, tree_construction_runtime) = measure_runtime<std::chrono::microseconds>(
                [this, power]() {
                    return std::make_shared<Tree>(this->get_tree(0)->root, this->data, this->tree_type, power, this->config);
                });
        }
        else {
            std::cout << "Compute tree from distance matrix..." << std::endl;

            std::tie(tree, tree_construction_runtime) = measure_runtime<std::chrono::microseconds>(
                [this, power]() {
                    return std::make_shared<Tree>(this->get_tree(0)->root, this->datm, this->tree_type, power, this->config);
                });
        }


        this->tree_construction_runtime[power] = tree_construction_runtime;

        trees.emplace(power, tree);
        return tree;
    }
}