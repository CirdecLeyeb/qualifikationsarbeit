import networkx as nx
import time
import random
import graph_generation as generate
from collections import defaultdict
import sensible_implementation as impl
import counting_implementation as count
import numpy as np
import matplotlib.pyplot as pt
import os

eps = 2e-14


def flow_correctness(G, s, t):
    node_balance = defaultdict(lambda : 0)
    faulty_edges = {}
    for u, v, val in G.edges.data('f', default = 0):
        node_balance[u] -= val
        node_balance[v] += val
        if G[u][v]["weight"] < val and abs(val - G[u][v]["weight"]) > eps:
            faulty_edges[(u,v)] = (G[u][v]["weight"], val, val - G[u][v]["weight"])
    unbalanced_nodes = {}
    for n in G:
        if abs(node_balance[n]) > eps:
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

def alg_and_string (alg):
    if type(alg) is str:
        return getattr(impl, alg), alg
    else:
        return alg, alg.__name__

def algorithm_correctness (alg, 
               smallest_n = 0, 
               graph_types = ["rand_bipart_dir_network", 
                             "real_rand_bipart_dir_network",
                             "rand_network", 
                             "rand_weight_graph"],
              specific_graph = None,
              max_time = 1):
    alg, alg_string = alg_and_string(alg)
    
    error = False
    if specific_graph:
        graph_types = ["specific graph"]
    
    print(f"++++++ Commencing Test on ++++++\n{alg_string}\n________________________________")
    
    for graph_type in graph_types:
        print("Testing: ", graph_type, end = "\t")
        generate_graph = specific_graph or getattr(generate, graph_type)
        time_passed = 0
        n = smallest_n or 100
        while time_passed < max_time:
            print(n, end = "\t")
            test_graph = specific_graph or generate_graph(n)
            start = time.time()
            if "fixed_start" in test_graph.graph:
                s, t = test_graph.graph["fixed_start"]
            else:
                s, t = random.sample(list(test_graph.nodes), k = 2)
            correct_flow_val = nx.maximum_flow(test_graph, s, t, capacity="weight")[0]
            calculated_flow = alg(test_graph, s, t)
            if type(calculated_flow) is tuple:
                calculated_flow = calculated_flow[-1]
            
            correctness = flow_correctness(test_graph, s, t)
            if correctness[0]:
                if abs(correct_flow_val - calculated_flow) > 10*eps:
                    print("\nPotenzial nicht ausgereizt: ", calculated_flow, correct_flow_val, 
                          "diff", np.abs(correct_flow_val - calculated_flow))
                    error = True
            else:
                print("")
                for s in correctness[1:]:
                     print(s)
                print("Error with: ", graph_type, n)
                return False
            time_passed = time.time() - start
            n = n + 100
        print("")
    if not error:
        print(alg_string + " has passed all tests.")
        return True
    return False
    
def time_spent(alg, 
               node_count = [100, 125, 150], 
               graph_type = "rand_bipart_dir_network",
               num_of_tries = 10,
               specific_graphs = None):
    alg, alg_string = alg_and_string(alg)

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
    
def compare_runtimes(algs, 
               node_count = [100, 125, 150], 
               graph_type = "rand_bipart_dir_network",
               num_of_tries = 10,
               specific_graphs = None):
    list_of_comb = [alg_and_string(alg) for alg in algs]
    
    output = defaultdict(lambda : [])
    
    if specific_graphs:
        num_of_tries = len(specific_graphs)
    else:
        specific_graphs = [None for _ in range(num_of_tries)]
        
   
    print("Simulating: ", graph_type)
    graph_generator = getattr(generate, graph_type)
    for n in node_count:
        print("Creating graphs with n =", n)
        times_with_this_n = defaultdict(lambda : [])
        for i in range(num_of_tries):
            G = specific_graphs[i] or graph_generator(n)
            if "fixed_start" in G.graph:
                s, t = G.graph["fixed_start"]
            else:
                s, t = random.choices(list(G.nodes), k = 2)
            o = 0
            for alg, alg_name in list_of_comb:
                start = time.time()
                calculated_flow = alg(G, s, t)
                time_passed = time.time() - start
                #output[o].append((n, time_passed))
                impl.reset_Graph(G)
                times_with_this_n[o].append(time_passed)
                o += 1
            
        for alg_name in times_with_this_n:
             output[alg_name].append((n, np.mean(times_with_this_n[alg_name])))
    return output

def compare_ops(alg_names, 
               node_count = [100, 125, 150], 
               graph_type = "complicated_scheduling_network",
               num_of_tries = 10,
               specific_graphs = None):
    
    list_of_comb = [(getattr(impl, alg), getattr(count, alg), alg) for alg in alg_names]
    output = defaultdict(lambda : defaultdict(lambda : defaultdict(lambda : [])))
    
    if specific_graphs:
        num_of_tries = 1
        node_count = [len(G) for G in specific_graphs]
    else:
        specific_graphs = [[None for __ in range(num_of_tries)] for _ in node_count]
   
    print("Simulating: ", graph_type)
    graph_generator = getattr(generate, graph_type)
    for n_iterator in range(len(node_count)):
        n = node_count[n_iterator]
        print("Creating graphs with n ≈", n)
        for i in range(num_of_tries):
            G = specific_graphs[n_iterator].pop() or graph_generator(n)
            s, t = G.graph["fixed_start"]
            for simple_alg, count_alg, alg_name in list_of_comb:
                operations_count = count_alg(G, s, t)[0].summarize()
                impl.reset_Graph(G)
                start = time.time()
                simple_alg(G, s, t)
                time_passed = time.time() - start
                output["time"][alg_name][len(G)].append(time_passed)
                impl.reset_Graph(G)
                for keyw in operations_count:
                    output[keyw][alg_name][len(G)].append(operations_count[keyw])
    return dict(output)





def plot_compare_ops(alg_names, 
               node_count = [100, 125, 150], 
               graph_type = "complicated_scheduling_network",
               num_of_tries = 10,
               specific_graphs = None):
    data = compare_ops(alg_names = alg_names, 
               node_count = node_count, 
               num_of_tries = num_of_tries,
               graph_type = graph_type,
               specific_graphs = specific_graphs)
    
    node_count = set()
    for keyw in data:
        for alg_name in alg_names:
            node_count.update(set(data[keyw][alg_name]))
    node_count = sorted(list(node_count))
      
    for op in data:
        for alg_name in alg_names:
            pt.plot(node_count, [np.mean(data[op][alg_name][n]) for n in node_count], "x:")
        #pt.xticks(x, operations)
        pt.xlabel(op)
        pt.legend(alg_names)
        pt.show()
        
        
def plot_saved_comparison(alg_names, 
                          num_range = [], 
                          graph_type = "complicated_scheduling_network",
                          lowest_date = 0):
    folder = f"data/results/{graph_type}"
    files = os.listdir(folder)
    data = defaultdict(lambda : defaultdict(lambda : list()))
    
    if not num_range:
        lowest_val = 0
        highest_val = np.inf
    elif len(num_range) == 1:
        lowest_val = num_range[0]
        highest_val = np.inf
    else:
        lowest_val, highest_val = num_range
    if not type(lowest_date) is int:
        lowest_date = time.mktime(lowest_date.timetuple())
    
    for alg in alg_names:
        for relevant_file in [s for s in files if s.startswith(alg)]:
            with open(folder + "/" + relevant_file) as file:
                lines = file.read().split("\n")
                for line in lines:
                    keyw = relevant_file[len(alg)+1:-4]
                    if not line:
                        continue
                    n, e, val, date, test = eval(line)
                    data["Edges"][alg].append((n, e))
                    if lowest_val < n and n < highest_val and lowest_date < date:
                        if keyw == "phases_iterations":
                            keyw = "phases"
                            data[keyw][alg].append((n, val[0]))
                            keyw = "iterations"
                            val = val[1]
                        data[keyw][alg].append((n, val))
    
    pt.figure(figsize=(17,9))
    index = 1
    for keyw in data:
        pt.subplot(2,4,index)
        for alg_name in alg_names:
            data[keyw][alg_name].sort()
            x_data = [x for x,y in data[keyw][alg_name]]
            y_data = [y for x,y in data[keyw][alg_name]]
            pt.loglog(x_data, y_data, "x:")
        #pt.xticks(x, operations)
        if index == 1:
            pt.legend(alg_names)
        pt.xlabel(keyw)
        index += 1
    pt.legend(alg_names)
    pt.show()

        
        
        
def plot_saved_comparison_smart(alg_names, 
                          num_range = [], 
                          graph_type = "complicated_scheduling_network",
                          plot_over = "V*E"):
    folder = f"data/results/{graph_type}"
    files = os.listdir(folder)
    data = defaultdict(lambda : defaultdict(lambda : list()))
    
    if not num_range:
        lowest_val = 0
        highest_val = np.inf
    elif len(num_range) == 1:
        lowest_val = num_range[0]
        highest_val = np.inf
    else:
        lowest_val, highest_val = num_range
    
    for alg in alg_names:
        for relevant_file in [s for s in files if s.startswith(alg)]:
            keyw = relevant_file[len(alg)+1:-4]
            with open(folder + "/" + relevant_file) as file:
                lines = file.read().split("\n")
                for line in lines:
                    if not line:
                        continue
                    V, E, val, date, test = eval(line)
                    data_point = eval(plot_over)
                    if lowest_val < V and V < highest_val:
                        data[keyw][alg].append((data_point, val))

    for keyw in data:
        for alg_name in alg_names:
            data[keyw][alg_name].sort()
            x_data = [x for x,y in data[keyw][alg_name]]
            y_data = [y for x,y in data[keyw][alg_name]]
            pt.plot(x_data, y_data, "x:")
        #pt.xticks(x, operations)
        pt.xlabel(keyw)
        pt.legend(alg_names)
        pt.show()

        
        ######################################################
def plot_compare_ops_old(algs, 
               node_count = [100, 125, 150], 
               graph_type = "rand_bipart_dir_network",
               num_of_tries = 10,
               specific_graphs = None):
    data = compare_ops(algs, node_count, graph_type, num_of_tries, specific_graphs)
    alg_names = [alg_and_string(alg)[1] for alg in algs]
        ######################################################
    operations = set()
    for alg in data[node_count[-1]]:
        operations.update([keyw for keyw in data[node_count[-1]][alg] if data[node_count[-1]][alg][keyw] > 0])
    operations = list(operations)
    x = np.arange(len(operations))
        ######################################################
    for n in data:
        width = 0.6 / len(alg_names)
        off_set = - 0.3 + width/2
        for alg in alg_names:
            pt.bar(x + off_set, [data[n][alg][op] for op in operations], width)
            off_set += width
        pt.xticks(x, operations)
        pt.xlabel("operations")
        pt.legend(alg_names)
        pt.show()
        ######################################################

        ######################################################
def compare_ops_old(algs, 
               node_count = [100, 125, 150], 
               graph_type = "rand_bipart_dir_network",
               num_of_tries = 10,
               specific_graphs = None):
    list_of_comb = [alg_and_string(alg) for alg in algs]
    
    output = defaultdict(lambda : defaultdict(lambda : {}))
    
    if specific_graphs:
        num_of_tries = len(specific_graphs)
    else:
        specific_graphs = [None for _ in range(num_of_tries)]
        ######################################################
    print("Simulating: ", graph_type)
    graph_generator = getattr(generate, graph_type)
    for n in node_count:
        print("Creating graphs with n =", n)
        times_with_this_n = defaultdict(lambda : defaultdict(lambda : []))
        for i in range(num_of_tries):
            G = specific_graphs[i] or graph_generator(n)
            if "fixed_start" in G.graph:
                s, t = G.graph["fixed_start"]
            else:
                s, t = random.choices(list(G.nodes), k = 2)
            for alg, alg_name in list_of_comb:
                operations_count = alg(G, s, t)[0].summarize()
                impl.reset_Graph(G)
                for keyw in operations_count:
                    times_with_this_n[alg_name][keyw].append(operations_count[keyw])
            
        for alg, alg_name in list_of_comb:
            for keyw in operations_count:
                output[n][alg_name][keyw] = np.mean(times_with_this_n[alg_name][keyw])
    return dict(output)
          ######################################################

        
        
        
        
        
        
        
        
        
        
        
        
        
        
        