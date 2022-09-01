import networkx as nx
import time
import random
import graph_generation as generate
from collections import defaultdict
import numpy as np


def flow_correctness(G, s, t):
    node_balance = defaultdict(lambda : 0)
    faulty_edges = {}
    for u, v, val in G.edges.data('f', default = 0):
        node_balance[u] -= val
        node_balance[v] += val
        if G[u][v]["weight"] < val:
            faulty_edges[(u,v)] = (G[u][v]["weight"], val)
    unbalanced_nodes = {}
    for n in G:
        if abs(node_balance[n]) > 1e-14:
            unbalanced_nodes[n] = node_balance[n]
    if s in unbalanced_nodes:
        del unbalanced_nodes[s]
    if t in unbalanced_nodes:
        del unbalanced_nodes[t]
    return (len(unbalanced_nodes) + len(faulty_edges)) == 0, "unbalanced Nodes:", unbalanced_nodes, "faulty_edges:", faulty_edges

def net_flow(G, n = "s"):
    return sum(G[n][v]["f"] for v in G[n] if "f" in G[n][v]) - sum(G[v][n]["f"] for v in G if (G.has_edge(v, n) and "f" in G[v][n]))
                
def cut_flow(G, nodes = ["s"]):
    return sum(net_flow(G, n) for n in nodes)

def cut_capacity (G, nodes = ["s"]):
    sum(G[u][v]["c"] for (u,v) in G.edges if u in nodes and not v in nodes)

def all_nodes_reachable_from (G, n = "s"):
    out = {n}
    reachable = {key for key, value in G[n].items()}
    while (not out >= reachable):
        out |= reachable
        for v in reachable - out:
            reachable |= {key for key, value in G[n].items()}
    return out

def algorithm_correctness (alg, 
               smallest_n = 0, 
               graph_types = ["create_rand_bipart_dir_network", 
                             "create_real_rand_bipart_dir_network",
                             "create_rand_network", 
                             "get_rand_weight_graph"],
              specific_graph = None):
    error = False
    if specific_graph:
        graph_types = ["specific graph"]
    
    for graph_type in graph_types:
        print("Testing: ", graph_type)
        generate_graph = specific_graph or getattr(generate, graph_type)
        time_passed = 0
        n = smallest_n or 75
        while time_passed < 1:
            test_graph = specific_graph or generate_graph(n)
            start = time.time()
            if "fixed_start" in test_graph.graph:
                s, t = test_graph.graph["fixed_start"]
            else:
                s, t = random.choices(list(test_graph.nodes), k = 2)
            correct_flow_val = nx.maximum_flow(test_graph, s, t, capacity="weight")[0]
            calculated_flow = alg(test_graph, s, t)
            correctness = flow_correctness(test_graph, s, t)
            if correctness[0]:
                print("Correct Flow", end="\t")
                if abs(correct_flow_val - calculated_flow) > 1e-12:
                    print("Potenzial nicht ausgereizt: ", calculated_flow, correct_flow_val, 
                          "diff", np.abs(correct_flow_val - calculated_flow))
                    error = True
                else:
                    print("is maximal")
            else:
                for s in correctness[1:]:
                     print(s)
                print("Error with: ", graph_type, n)
                return False
            time_passed = time.time() - start
            n *= 2
    if not error:
        print("All tests have been passed")
        return True
    return False
    
def time_spent(alg, 
               node_count = [100, 125, 150], 
               graph_type = "create_rand_bipart_dir_network",
               num_of_tries = 10,
               specific_graphs = None):

    output = []
    
    if specific_graphs:
        num_of_tries = len(specific_graphs)
    else:
        specific_graph = [None for _ in range(num_of_tries)]
        
   
    print("Simulating: ", graph_type)
    graph_generator = getattr(generate, graph_type)
    for n in node_count:
        print("Creating graphs with n =", n)
        times_with_this_n = []
        for i in range(num_of_tries):
            G = specific_graph[i] or graph_generator(n)
            if "fixed_start" in G.graph:
                s, t = G.graph["fixed_start"]
            else:
                s, t = random.choices(list(G.nodes), k = 2)
            start = time.time()
            calculated_flow = alg(G, s, t)
            time_passed = time.time() - start
            times_with_this_n.append(time_passed)
        output.append((n, np.mean(times_with_this_n)))
    return output