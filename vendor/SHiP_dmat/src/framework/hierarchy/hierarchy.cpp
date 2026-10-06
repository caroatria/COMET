#include "hierarchy.hpp"

#include <framework/tree_structure.hpp>
#include <pch.hpp>


/*
    The function that creates the list of cost_decrease annotations.
    It returns a list with the length of number of leaves, as we only store maximal annotations for each center.
*/
void Tree::annotate_tree(std::shared_ptr<Node> root, std::vector<std::vector<double>>& data) {
    this->max_cost = (double)root->size * this->cost_function(root->cost);
    this->k_solutions = std::vector<std::shared_ptr<Annotation>>(root->size);

    struct Frame {
        std::shared_ptr<Node> node;
        bool childrenProcessed;  // Indicate whether the "recursive call" is on its way up or down
        long long level;         // Avoid doing computations more than necessarily, also helsp in the edge case of the root being the best cluster (which we do not allow)

        Frame(std::shared_ptr<Node> node, bool childrenProcessed, long long level)
            : node(std::move(node)), childrenProcessed(childrenProcessed), level(level) {}
    };
    std::vector<Frame> callStack;
    std::vector<std::pair<double, long long>> returnStack;

    callStack.emplace_back(root, false, 0);
    while (!callStack.empty()) {
        Frame& frame = callStack.back();
        std::shared_ptr<Node> node = frame.node;
        long long level = frame.level;

        if (!frame.childrenProcessed) {
            frame.childrenProcessed = true;
            node->level = level;
            for (std::shared_ptr<Node> child : node->children) {
                callStack.emplace_back(child, false, level + 1);
            }

            if (node->children.empty()) {
                auto parent = node->parent.lock();
                double parent_cost = parent ? this->cost_function(parent->cost) : this->cost_function(node->cost);
                double center_cost = this->cost_function(node->cost);
                double diff_cost = parent_cost - center_cost;

                std::shared_ptr<Annotation> annotation = std::make_shared<Annotation>(diff_cost, node->id);

                this->k_solutions[node->id] = annotation;
                annotation->orig_node = node;  // New for better tree construction
                node->anno = annotation;       // New for better tree construction

                returnStack.emplace_back(center_cost, node->id);
                callStack.pop_back();
            }
        } else {
            std::shared_ptr<Node> parent = node->parent.lock();
            double parent_cost = parent ? this->cost_function(parent->cost) : this->cost_function(node->cost);
            double node_cost = this->cost_function(node->cost);

            double best_cost = std::numeric_limits<double>::infinity();
            long long best_center = -1;
            std::vector<long long> centers;
            for (std::shared_ptr<Node> child : node->children) {
                // Run through the children of the current node and find the lowest
                auto [child_cost, child_id] = returnStack.back();
                returnStack.pop_back();

                double curr_cost = node_cost * (double)(node->size - child->size) + child_cost;

                if (curr_cost <= best_cost) {
                    best_cost = curr_cost;
                    best_center = child_id;
                }
                centers.push_back(child_id);
            }
            // For parent node the cost decrease is just the cost of k=1 solution
            double cost_decrease = parent_cost * (double)node->size - best_cost;
            // Update annotation list
            for (const long long center : centers) {
                if (center == best_center) {
                    continue;
                }
                this->k_solutions[center]->parent = this->k_solutions[best_center];
            }
            this->k_solutions[best_center]->cost_decrease = cost_decrease;
            this->k_solutions[best_center]->level = level;

            node->anno = this->k_solutions[best_center];
            returnStack.emplace_back(best_cost, best_center);
            callStack.pop_back();
        }
    }


    std::sort(this->k_solutions.begin(), this->k_solutions.end(), [](const std::shared_ptr<Annotation>& a, const std::shared_ptr<Annotation>& b) {
        return *a > *b;
    });

    // Create the tree with heuristics based placement of equidistant branches. This is why we need the dataset here.

    //new if-clause for distance matrix case:
    
    if (!data.empty()) {

    std::vector<std::string> keys = {"tiebreaker_method", "tiebreaker"};
    std::vector<std::string> euclidean_aliases = {"euclidean_distance", "euclidean_dist", "euclidean"};
    std::string tiebreaker_method = get_config_value(this->config, keys, euclidean_aliases[0]);
    if (check_key_occurs(tiebreaker_method, euclidean_aliases)) {
        optimize_annotations(root, data);
    } else if (tiebreaker_method != "random") {
        LOG_WARN << "Invalid value for '" << keys[0] << "': '" << tiebreaker_method
                 << "'. Using default: '" << euclidean_aliases[0] << "'";
    }

      } else {
        LOG_INFO << "Skipping optimize_annotations (no raw data provided).";
        std::cout << "Skipping optimize_annotations (no raw data provided)." << std::endl;

    }
    
    this->cost_decreases.clear();
    this->cost_decreases.reserve(this->k_solutions.size());
    for (std::shared_ptr<Annotation> anno : this->k_solutions) {
        this->cost_decreases.push_back(anno->cost_decrease);
    }
}



//new version for distance matrix
void Tree::annotate_tree(std::shared_ptr<Node> root, arma::mat& dmat) {


    this->max_cost = (double)root->size * this->cost_function(root->cost);
    this->k_solutions = std::vector<std::shared_ptr<Annotation>>(root->size);

    struct Frame {
        std::shared_ptr<Node> node;
        bool childrenProcessed;  // Indicate whether the "recursive call" is on its way up or down
        long long level;         // Avoid doing computations more than necessarily, also helsp in the edge case of the root being the best cluster (which we do not allow)

        Frame(std::shared_ptr<Node> node, bool childrenProcessed, long long level)
            : node(std::move(node)), childrenProcessed(childrenProcessed), level(level) {}
    };
    std::vector<Frame> callStack;
    std::vector<std::pair<double, long long>> returnStack;

    callStack.emplace_back(root, false, 0);
    while (!callStack.empty()) {
        Frame& frame = callStack.back();
        std::shared_ptr<Node> node = frame.node;
        long long level = frame.level;

        if (!frame.childrenProcessed) {
            frame.childrenProcessed = true;
            node->level = level;
            for (std::shared_ptr<Node> child : node->children) {
                callStack.emplace_back(child, false, level + 1);
            }

            if (node->children.empty()) {
                auto parent = node->parent.lock();
                double parent_cost = parent ? this->cost_function(parent->cost) : this->cost_function(node->cost);
                double center_cost = this->cost_function(node->cost);
                double diff_cost = parent_cost - center_cost;

                std::shared_ptr<Annotation> annotation = std::make_shared<Annotation>(diff_cost, node->id);

                this->k_solutions[node->id] = annotation;
                annotation->orig_node = node;  // New for better tree construction
                node->anno = annotation;       // New for better tree construction

                returnStack.emplace_back(center_cost, node->id);
                callStack.pop_back();
            }
        } else {
            std::shared_ptr<Node> parent = node->parent.lock();
            double parent_cost = parent ? this->cost_function(parent->cost) : this->cost_function(node->cost);
            double node_cost = this->cost_function(node->cost);

            double best_cost = std::numeric_limits<double>::infinity();
            long long best_center = -1;
            std::vector<long long> centers;
            for (std::shared_ptr<Node> child : node->children) {
                // Run through the children of the current node and find the lowest
                auto [child_cost, child_id] = returnStack.back();
                returnStack.pop_back();

                double curr_cost = node_cost * (double)(node->size - child->size) + child_cost;

                if (curr_cost <= best_cost) {
                    best_cost = curr_cost;
                    best_center = child_id;
                }
                centers.push_back(child_id);
            }
            // For parent node the cost decrease is just the cost of k=1 solution
            double cost_decrease = parent_cost * (double)node->size - best_cost;
            // Update annotation list
            for (const long long center : centers) {
                if (center == best_center) {
                    continue;
                }
                this->k_solutions[center]->parent = this->k_solutions[best_center];
            }
            this->k_solutions[best_center]->cost_decrease = cost_decrease;
            this->k_solutions[best_center]->level = level;

            node->anno = this->k_solutions[best_center];
            returnStack.emplace_back(best_cost, best_center);
            callStack.pop_back();
        }
    }


    std::sort(this->k_solutions.begin(), this->k_solutions.end(), [](const std::shared_ptr<Annotation>& a, const std::shared_ptr<Annotation>& b) {
        return *a > *b;
    });

    // Create the tree with heuristics based placement of equidistant branches. This is why we need the dataset here.

    //new if-clause for distance matrix case:
    
    if (!dmat.empty()) {

    std::vector<std::string> keys = {"tiebreaker_method", "tiebreaker"};
    std::vector<std::string> euclidean_aliases = {"euclidean_distance", "euclidean_dist", "euclidean"};
    std::string tiebreaker_method = get_config_value(this->config, keys, euclidean_aliases[0]);
    if (check_key_occurs(tiebreaker_method, euclidean_aliases)) {
        //optimize_annotations(root, data);

        std::cout << "annotate_tree for distance matrix: start optimization..." << std::endl;

        optimize_annotations_from_dmat(root, dmat);

    } else if (tiebreaker_method != "random") {
        LOG_WARN << "Invalid value for '" << keys[0] << "': '" << tiebreaker_method
                 << "'. Using default: '" << euclidean_aliases[0] << "'";
    }

      } else {
        LOG_INFO << "Skipping optimize_annotations (no raw data provided).";

    }
    
    this->cost_decreases.clear();
    this->cost_decreases.reserve(this->k_solutions.size());
    for (std::shared_ptr<Annotation> anno : this->k_solutions) {
        this->cost_decreases.push_back(anno->cost_decrease);
    }
}





/*
    Main workhorse function that creates the tree itself from the annotations.
    It also annotates each node in the tree with the k value that created it.
    This ensures it is easy to get out k solutions efficiently afterwards.
    Internal nodes end up having id of the center / cluster that its leaves will be part of.
*/
std::shared_ptr<Node> Tree::create_centroids_hierarchy() {
    std::shared_ptr<Node> root_pointer = std::make_shared<Node>(this->k_solutions[0]->center, 0.0);
    root_pointer->k = 1;
    this->k_solutions[0]->tree_node = root_pointer;

    for (unsigned long long i = 1; i < this->k_solutions.size(); i++) {
        std::shared_ptr<Annotation> curr_anno = this->k_solutions[i];
        std::shared_ptr<Node> new_node = std::make_shared<Node>(curr_anno->center, 0.0);
        new_node->k = i + 1;
        curr_anno->tree_node = new_node;
        std::shared_ptr<Annotation> parent_anno = curr_anno->parent.lock();
        std::shared_ptr<Node> parent_node = parent_anno->tree_node.lock();
        double cost = parent_node->cost;
        if (cost != curr_anno->cost_decrease && parent_node->children.size() > 0) {
            // No more new nodes added to current parent, update the pointers
            std::shared_ptr<Node> new_parent = parent_node->children[0];
            // parent, cost, id, k. We know the splitter is always the first entry.
            new_node->parent = new_parent;
            // we are done with the previous parent node that annotation pointed to
            parent_anno->tree_node = new_parent;
            new_parent->cost = curr_anno->cost_decrease;

            std::shared_ptr<Node> new_splitter = std::make_shared<Node>(new_parent->id, 0.0, std::vector<std::shared_ptr<Node>>(), new_parent, i + 1);
            new_splitter->parent = new_parent;

            new_parent->children.push_back(new_splitter);
            new_parent->children.push_back(new_node);
        } else if (parent_node->children.empty()) {
            // csize is 0 here [First child added to empty parent, add two nodes to parent]
            std::shared_ptr<Node> new_splitter = std::make_shared<Node>(parent_node->id, 0.0, std::vector<std::shared_ptr<Node>>(), parent_node, i + 1);  // parent, cost, id, k
            parent_node->cost = curr_anno->cost_decrease;
            new_node->parent = parent_node;

            parent_node->children.push_back(new_splitter);
            parent_node->children.push_back(new_node);
        } else {
            // Cost_decrease == parent cost_decrease
            parent_node->children.push_back(new_node);
            new_node->parent = parent_node;
        }
    }
    return root_pointer;
}



//################################ OPT TREE COMP ###################################


double Tree::sq_euclid_dist(std::vector<double>& p1, std::vector<double>& p2) {
    long long dim = p1.size();
    double total = 0;
    for (long long i = 0; i < dim; i++) {
        double diff = p1[i] - p2[i];
        total += diff * diff;
    }
    return total;
}


/*
    Goes from the given start node and moves to the root, and checks if its representative is closer to equidistant points than current best equidistant point.
*/
void Tree::update_pointers(std::vector<double>& center, std::shared_ptr<Annotation> curr_anno, std::shared_ptr<Node> start_node, long long k) {
    start_node->k_marking = k;
    std::shared_ptr<Node> curr_node = start_node->parent.lock();
    while (curr_node != nullptr) {
        if (curr_node->k_marking == -1) {
            curr_node->k_marking = k;
        }
        for (std::shared_ptr<Node> child : curr_node->children) {
            if (child->k_marking == -1) {  // We only care about unmarked subtrees
                double dist = sq_euclid_dist(center, child->representative);
                if (dist < child->closest_center && child->anno->cost_decrease != curr_anno->cost_decrease) {  // The rhs here is to ensure that we with triplets do not make weird double nodes.
                    child->closest_center = dist;
                    child->anno->parent = curr_anno;  // This might just update the annotation to be the current one anyway
                }
            }
        }
        curr_node = curr_node->parent.lock();
    }
}


/*
    Computes the mean representative point for each node in the tree bottom up.
    Also "resets" k_markings and closest center values.
*/
void Tree::compute_representatives(std::shared_ptr<Node> root, std::vector<std::vector<double>>& data) {
    std::vector<std::pair<std::shared_ptr<Node>, bool>> stack;
    stack.emplace_back(root, false);
    while (!stack.empty()) {
        auto [node, processed_children] = stack.back();
        stack.pop_back();
        node->k_marking = -1;
        node->closest_center = std::numeric_limits<double>::infinity();

        if (node->children.empty()) {
            node->representative = data[node->id];
        } else {
            if (!processed_children) {
                stack.emplace_back(node, true);
                for (std::shared_ptr<Node> child : node->children) {
                    stack.emplace_back(child, false);
                }
            } else {
                long long dim = data[0].size();
                std::vector<double> new_rep(dim, 0);
                for (std::shared_ptr<Node> child : node->children) {
                    std::vector<double>& c_rep = child->representative;
                    for (long long i = 0; i < dim; i++) {
                        new_rep[i] += c_rep[i] * (double)child->size;
                    }
                }
                for (long long i = 0; i < dim; i++) {
                    new_rep[i] /= (double)node->size;
                }
                node->representative = new_rep;
            }
        }
    }
}


/*
    Gets as input the sorted list of annotations.
    It computes bottom up the center markings - if a child of its path is unmarked (could have been marked by another previous center),
    then update that annotation to point to this if the distance is smaller than the one currently for the one it is pointing to.
    It might just reupdate to the original one, but this is negligible overhead from not having an arbitrary line of code checking this.
*/
void Tree::optimize_annotations(std::shared_ptr<Node> root, std::vector<std::vector<double>>& data) {
    compute_representatives(root, data);
    for (unsigned long long i = 0; i < this->k_solutions.size(); i++) {
        std::shared_ptr<Annotation> curr_anno = this->k_solutions[i];
        std::vector<double>& curr_center_point = data[curr_anno->center];
        std::shared_ptr<Node> curr_node = curr_anno->orig_node.lock();
        update_pointers(curr_center_point, curr_anno, curr_node, i);
    }
}



// Optimize annotations using distance matrix (medoid-based)
void Tree::optimize_annotations_from_dmat(std::shared_ptr<Node> root, arma::mat& dmat) {
    LOG_INFO << "[OPT] Starting medoid-based representatives..." << std::endl;
    compute_representatives_from_dmat(root, dmat);
    LOG_INFO << "[OPT] Representatives computed." << std::endl;

    for (unsigned long long i = 0; i < this->k_solutions.size(); i++) {
        std::shared_ptr<Annotation> curr_anno = this->k_solutions[i];
        std::shared_ptr<Node> curr_node = curr_anno->orig_node.lock();
        if (curr_node) {
            LOG_INFO << "[OPT] Processing annotation " << i
                      << " for node " << curr_node->id
                      << " rep=" << curr_node->representative[0] << std::endl;
            update_pointers_from_dmat(curr_anno, curr_node, dmat, i);
        }
    }

    LOG_INFO << "[OPT] Finished optimize_annotations_from_dmat." << std::endl;
}






// Compute representatives using medoids 
void Tree::compute_representatives_from_dmat(std::shared_ptr<Node> root, arma::mat& dmat) {
    std::vector<std::pair<std::shared_ptr<Node>, bool>> stack;
    stack.emplace_back(root, false);

    while (!stack.empty()) {
        auto [node, processed_children] = stack.back();
        stack.pop_back();

        node->k_marking = -1;
        node->closest_center = std::numeric_limits<double>::infinity();

        if (node->children.empty()) {
            // Leaf node: representative is itself
            node->representative = { (double)node->id };
            LOG_INFO << "[REP] Leaf " << node->id << " representative = " << node->id << std::endl;
        } else {
            if (!processed_children) {
                stack.emplace_back(node, true);
                for (auto& child : node->children) {
                    stack.emplace_back(child, false);
                }
            } else {
                // Collect all leaves under this node
                std::vector<size_t> leaves;
                for (auto& child : node->children) {
                    for (double lid : child->representative) {
                        leaves.push_back((size_t)lid);
                    }
                }

                // Find medoid = leaf with minimal total distance to others
                double best_sum = std::numeric_limits<double>::infinity();
                size_t best_leaf = leaves.front();
                for (size_t candidate : leaves) {
                    double sum_dist = 0.0;
                    for (size_t other : leaves) {
                        sum_dist += dmat(candidate, other);
                    }
                    if (sum_dist < best_sum) {
                        best_sum = sum_dist;
                        best_leaf = candidate;
                    }
                }

                node->representative = { (double)best_leaf };
                LOG_INFO << "[REP] Internal node " << node->id
                          << " representative = " << best_leaf
                          << " (avg dist sum " << best_sum << ")" << std::endl;
            }
        }
    }
}



void Tree::update_pointers_from_dmat(
    std::shared_ptr<Annotation> curr_anno,
    std::shared_ptr<Node> start_node,
    arma::mat& dmat,
    long long k)
{
    start_node->k_marking = k;
    std::shared_ptr<Node> curr_node = start_node->parent.lock();

    LOG_INFO << "update_pointers_from_dmat: start_node = " << start_node->id
              << ", representative = " << start_node->representative[0]
              << ", k = " << k << std::endl;

    int total_checked = 0;
    int total_reassigned = 0;
    int total_errors = 0;

    while (curr_node) {
        if (curr_node->k_marking == -1) {
            curr_node->k_marking = k;

        }

        for (std::shared_ptr<Node> child : curr_node->children) {
            if (child->k_marking == -1) {
                size_t rep_child = (size_t)child->representative[0];
                size_t rep_start = (size_t)start_node->representative[0];
                total_checked++;

                if (rep_child >= dmat.n_rows || rep_start >= dmat.n_cols) {
                    std::cerr << "  ERROR: representative index out of range: "
                              << rep_child << " vs " << rep_start << std::endl;
                    total_errors++;
                    continue;
                }

                double dist = dmat(rep_child, rep_start);

                LOG_INFO << "    Checking child " << child->id
                          << " (rep=" << rep_child << "): dist=" << dist
                          << ", prev closest=" << child->closest_center
                          << std::endl;

                if (dist < child->closest_center &&
                    child->anno->cost_decrease != curr_anno->cost_decrease) {
                    child->closest_center = dist;
                    child->anno->parent = curr_anno;
                    total_reassigned++;
                    LOG_INFO << "      -> Reassigning child " << child->id
                              << " to parent anno from annotation "
                              << curr_anno->center << std::endl;
                }
            }
        }
        curr_node = curr_node->parent.lock();
    }

    LOG_INFO << "update_pointers_from_dmat SUMMARY: "
              << "checked=" << total_checked
              << ", reassigned=" << total_reassigned
              << ", errors=" << total_errors
              << std::endl;
}
