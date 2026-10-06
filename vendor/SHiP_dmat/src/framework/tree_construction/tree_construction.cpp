#include "tree_construction.hpp"

#include <pch.hpp>

#include "adapter/DCTree_adapter.hpp"
#include "adapter/HST_adapter.hpp"
#include "adapter/mlpack_trees_adapter.hpp"
#include "adapter/parse_json_to_tree.hpp"
#include "available_trees.hpp"


// Construct an UltrametricTree given the `tree_type` string
UltrametricTree constructUltrametricTree(std::vector<std::vector<double>>& data, UltrametricTreeType tree_type, const std::unordered_map<std::string, std::string> &config) {
    switch (tree_type) {
        case UltrametricTreeType::LoadTree: {
            return parse_json_to_tree(config);
        }
        case UltrametricTreeType::DCTree: {
            return build_from_DCTree(data, config);
        }
        case UltrametricTreeType::HST: {
            return build_from_HST(data, config);
        }
        case UltrametricTreeType::KDTree:
        case UltrametricTreeType::MeanSplitKDTree:
        case UltrametricTreeType::BallTree:
        case UltrametricTreeType::MeanSplitBallTree:
        case UltrametricTreeType::RPTree:
        case UltrametricTreeType::MaxRPTree:
        case UltrametricTreeType::UBTree:
        case UltrametricTreeType::RTree:
        case UltrametricTreeType::RStarTree:
        case UltrametricTreeType::XTree:
        case UltrametricTreeType::HilbertRTree:
        case UltrametricTreeType::RPlusTree:
        case UltrametricTreeType::RPlusPlusTree:
        case UltrametricTreeType::CoverTree: {
            return build_from_MLPackTree(data, tree_type, config);
        }
        default: {
            LOG_ERROR << "Selected UltrametricTreeType '" << ultrametric_tree_type_to_string(tree_type) << "' is invalid!";
            throw std::invalid_argument("Invalid UltrametricTreeType");
        }
    }
}


#include <armadillo>

// Construct an UltrametricTree given the tree_type and a distance matrix
UltrametricTree constructUltrametricTreeFromDistanceMatrix(
    arma::mat& dmat,
    UltrametricTreeType tree_type,
    const std::unordered_map<std::string, std::string>& config) 
{
    switch (tree_type) {
        case UltrametricTreeType::LoadTree: {
            return parse_json_to_tree(config);
        }
        case UltrametricTreeType::DCTree: {
            return build_from_DCTree(dmat, config);   // <-- distance-matrix overload
            std::cout << "Ultrametric DCTree from distance matrix constructed!" << std::endl;

        }
        
        case UltrametricTreeType::HST: {
            // HST normally needs raw points → here either:
            // 1. Throw error, or
            // 2. Implement a distance-matrix HST builder (if you plan to support it)
            LOG_ERROR << "HST from distance matrix not yet supported!";
            throw std::invalid_argument("HST does not support distance matrix input.");
        }
        case UltrametricTreeType::KDTree:
        case UltrametricTreeType::MeanSplitKDTree:
        case UltrametricTreeType::BallTree:
        case UltrametricTreeType::MeanSplitBallTree:
        case UltrametricTreeType::RPTree:
        case UltrametricTreeType::MaxRPTree:
        case UltrametricTreeType::UBTree:
        case UltrametricTreeType::RTree:
        case UltrametricTreeType::RStarTree:
        case UltrametricTreeType::XTree:
        case UltrametricTreeType::HilbertRTree:
        case UltrametricTreeType::RPlusTree:
        case UltrametricTreeType::RPlusPlusTree:
        case UltrametricTreeType::CoverTree: {
            LOG_ERROR << "MLPack trees require raw feature data, not a distance matrix.";
            throw std::invalid_argument("This tree type does not support distance matrix input.");
        }
        default: {
            LOG_ERROR << "Selected UltrametricTreeType '" 
                      << ultrametric_tree_type_to_string(tree_type)
                      << "' is invalid!";
            throw std::invalid_argument("Invalid UltrametricTreeType");
        }
    }
}
