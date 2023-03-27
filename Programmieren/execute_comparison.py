import networkx as nx
import time
import os
import sys
import random
from collections import defaultdict
import numpy as np

import sensible_implementation as impl
import counting_implementation as count
import graph_generation as generate
import fbb_operations as fbb

def cls():
    os.system('cls' if os.name=='nt' else 'clear')

def yield_comparison(alg_names, 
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
   
    yield (False, "Start", {"node_count":node_count, "num_of_tries":num_of_tries})
    graph_generator = getattr(generate, graph_type)
    for n_iterator in range(len(node_count)):
        n = node_count[n_iterator]
        yield (False, "new_n", {"n":n})
        for i in range(num_of_tries):
            G = specific_graphs[n_iterator].pop() or graph_generator(n)
            actual_V = len(G)
            actual_E = len(G.edges)
            s, t = G.graph["fixed_start"]
            yield (False, "Graph_generated", {"current_i":i, "actual_V":actual_V, "actual_E":actual_E})
            for simple_alg, count_alg, alg_name in list_of_comb:
                yield (False, "start counting", {"current_alg":alg_name})
                start = time.time()
                operations_count = count_alg(G, s, t)[0].summarize()
                time_passed = time.time() - start
                operations_count["count_time"] = time_passed
                yield (False, "resetting Graph", {})
                impl.reset_Graph(G)
                yield (False, "calculating time", {})
                start = time.time()
                simple_alg(G, s, t)
                time_passed = time.time() - start
                operations_count["time"] = time_passed
                yield (False, "algorithm completed", {})
                impl.reset_Graph(G)
                yield (True, alg_name, actual_V, actual_E, operations_count)
        yield (False, "n completed", {})
        
def yield_comparison_fbb(alg_names, 
               node_count = [300,400,500], 
               num_of_tries = 10,
               specifics = None):
    list_of_comb = [(getattr(impl, alg), getattr(count, alg), alg) for alg in alg_names]
    graph_type = "graph_from_circuit"
    
    if specifics:
        d = fbb.get_dict_with_sizes()
        node_count = [d[filename] for filename in specifics]
    else:
        specifics = [None for _ in node_count]
   
    yield (False, "Start", {"node_count":node_count, "num_of_tries":num_of_tries})
    graph_generator = getattr(generate, graph_type)
    for n_iterator in range(len(node_count)):
        n = node_count[n_iterator]
        yield (False, "new_n", {"n":n})
        for i in range(num_of_tries):
            G = graph_generator(n, specifics[n_iterator])
            actual_V = len(G)
            actual_E = len(G.edges)
            s, t = G.graph["fixed_start"]
            yield (False, "Graph_generated", {"current_i":i, "actual_V":actual_V, "actual_E":actual_E})
            for simple_alg, count_alg, alg_name in list_of_comb:
                yield (False, "start counting", {"current_alg":alg_name})
                correct = False
                while not correct:
                    #try:
                        start = time.time()
                        correct, operations_count = fbb.counting(count_alg, G, s, t)
                        time_passed = time.time() - start
                        if not correct:
                            yield (False, "restart bc overshot", {})
                    #except Exception as e: 
                        #print(e)
                        #correct = False
                        #time.sleep(1)
                        #yield (False, "Error occured", {})
                operations_count["count_time"] = time_passed
                yield (False, "resetting Graph", {})
                impl.reset_Graph(G)
                yield (False, "calculating time", {})
                correct = False
                while not correct:
                    #try:
                        correct, time_passed = fbb.calculating(simple_alg, G, s, t)
                        if not correct:
                            yield (False, "restart bc overshot", {})
                    #except Exception as e: 
                        #print(e)
                        #correct = False
                        time.sleep(1)
                        #yield (False, "Error occured", {})
                operations_count["time"] = time_passed
                yield (False, "algorithm completed", {})
                impl.reset_Graph(G)
                yield (True, alg_name, actual_V, actual_E, operations_count)
        yield (False, "n completed", {})

def processing_comparison(alg_names, 
               node_count = [100, 125, 150], 
               graph_type = "complicated_scheduling_network",
               num_of_tries = 10,
               specific_graphs = None):
    data = {"alg_names":alg_names, "node_count":node_count, "graph_type":graph_type,
            "num_of_tries":num_of_tries, "specific_graphs":specific_graphs}
    if not os.path.exists("data\\results\\%s"%graph_type):
        os.makedirs("data\\results\\%s"%graph_type)
    for out in yield_comparison(alg_names, node_count, graph_type, num_of_tries, specific_graphs):
        if out[0]:
            alg_name, V, E, operations_count = out[1:]
            for keyw in operations_count:
                with open("data\\results\\%s\\%s_%s.txt"%(graph_type, alg_name, keyw), "a") as file:
                    file.write(f'{V}, {E}, {operations_count[keyw]}, {time.time()}, True\n')
        else:
            update_progress(data, out[1], **out[2])

def processing_fbb_comparison(alg_names, 
               node_count = [100, 125, 150], 
               num_of_tries = 10,
               specifics = None):
    graph_type = "graph_from_circuit"
    data = {"alg_names":alg_names, "node_count":node_count, "graph_type":graph_type,
            "num_of_tries":num_of_tries, "specific_graphs":specifics}
    if not os.path.exists("data\\results\\%s"%graph_type):
        os.makedirs("data\\results\\%s"%graph_type)
    for out in yield_comparison_fbb(alg_names, node_count, num_of_tries, specifics):
        if out[0]:
            alg_name, V, E, operations_count = out[1:]
            for keyw in operations_count:
                with open("data\\results\\%s\\%s_%s.txt"%(graph_type, alg_name, keyw), "a") as file:
                    file.write(f"{V}, {E}, {operations_count[keyw]}, {time.time()}, True\n")
        else:
            update_progress(data, out[1], **out[2])
            
def update_progress(data, message, clear_method = cls, **changed_data):
    for key in changed_data:
        data[key] = changed_data[key]
    if message == "Start":
        data["starttext"] = f"Started process: Testing {data['alg_names']}\n"
        data["starttext"] += f"on {data['graph_type']}\t{data['specific_graphs'] or ''}\n"
        data["starttext"] += f"Approximate graph_sizes: {data['node_count']} "
        data["starttext"] += f"({data['num_of_tries']} iterations each time)\n\n"
        text = []
        data['starttime'] = time.time()
    else:
        text = data["text"]
        if message == "new_n":
            node_count_numpy = np.asarray(data["node_count"])/1000
            index_current_n = data['node_count'].index(data['n'])
            progress = np.sum((node_count_numpy**3)[:index_current_n]) / np.sum(node_count_numpy**3)
            data['current_progress'] = progress
            data['partial_progress'] = (data["n"]/1000)**3 / np.sum(node_count_numpy**3) /data['num_of_tries']
            text = [first_bar(data, 40)]
        elif message == "Graph_generated":
            progress = data["current_i"]/data['num_of_tries']
            time_string = f"{time.strftime('%X')}"
            text = [first_bar(data, 40), second_bar(data, 40),
                    f"{time_string} - Creation of graph\n" + "_"*27]
            data["current_progress"] += data["partial_progress"]
        elif message == "start counting":
            text = text[:3]
            text[1] = second_bar(data, 40, data['current_alg'])
            text.append(f"{time.strftime('%X')} - Started counting with {data['current_alg']}")
        elif message == "resetting Graph":
            text.append(f"{time.strftime('%X')} - Finished counting -> resetting graph")
        elif message == "calculating time":
            text.append(f"{time.strftime('%X')} - Started calculation for time measure")
        elif message == "algorithm completed":
            text.append(f"{time.strftime('%X')} - Finished calculation -> resetting graph")
        elif message == "restart bc overshot":
            text.append(f"{time.strftime('%X')} - Restarted because Bipartition got out of hand")
        elif message == "Error occured":
            text.append(f"{time.strftime('%X')} - Restarted because an error occured")
        elif message == "n completed":
            data["starttext"] = (data["starttext"][:-1] + 
                f"{time.strftime('%X')} - {100*data['current_progress']:5.2f}% - "+
                f"({time.strftime('%X',time.gmtime(time.time() - data['starttime']))} elapsed) - "+
                f"Finished n ≈ {data['n']}\n\n")
            text = data["text"]
            data["current_i"] += 1
            text[:2] = [first_bar(data, 40), second_bar(data, 40)]
    data["text"] = text
    clear_method()
    print(data["starttext"] + "\n".join(text))
    
def first_bar(data, bar_length):
    bar = get_bar(bar_length, data['current_progress'])
    percentil = 100*data['current_progress']
    return f"+{bar}+ {percentil:5.2f}% overall progress, currently at n ≈ {data['n']}"
        
def second_bar(data, bar_length, current_alg = False):
    abs_progress = data["current_i"]
    if current_alg:
        abs_progress += data['alg_names'].index(data['current_alg'])/len(data['alg_names'])
    progress = abs_progress/data['num_of_tries']
    return f"+{get_bar(bar_length, progress)}+ {data['current_i']:2.0f} graph(s) done out of {data['num_of_tries']} at the current size\n"
    
def get_bar(bar_length, progress):
    block = int(bar_length * progress)
    part = bar_length * (progress - (block/bar_length))
    return ("█" * block + partial_block(part, bar_length-block)).ljust(bar_length)

def partial_block(part, empty_spaces):
    if empty_spaces == 0:
        return ""
    elif part > 3/4:
        return "▓"
    elif part > 1/2:
        return "▒"
    elif part > 1/4:
        return "░" 
    else:
        return " "
    
    
    
if __name__ == "__main__":
    # Standard-Arguments
    alg_names = ["Edmonds_Karp", "dinic", "preflow_push"]
    node_count = range(500,1000,100)
    graph_type = "complicated_scheduling_network"
    num_of_tries = 3
    lower, upper = np.inf, 0
    
    
    keywds = sys.argv[1::2]
    for i in range(len(keywds)):
        keyword = keywds[i]
        value = sys.argv[2*i + 2]
        if keyword == "-type":
            try:
                value = int(value)
                graph_type = ["complicated_scheduling_network", "graph_from_image", "graph_from_circuit"][eval(value)]
            except:
                value = sys.argv[2*i + 2]
                graph_type = value
        elif keyword == "-algs":
            print(value)
            alg_names = eval(value)
        elif keyword == "-n":
            num_of_tries = eval(value)
        elif keyword == "-nodes":
            node_count = eval(value)
        elif keyword == "-bounds":
            lower, upper = eval(value)
    if graph_type != "graph_from_circuit":
        processing_comparison(alg_names = alg_names, 
                   node_count = node_count,
                   graph_type = graph_type,
                   num_of_tries = num_of_tries)
    else:
        folder = "data\\circuits\\"
        all_circuits = [s for s in os.listdir(folder) if s.endswith(".bench")]
        not_all_circuits = [s for s in all_circuits if lower < int(s.split(".")[0][1:]) and int(s.split(".")[0][1:]) < upper]
        processing_fbb_comparison(alg_names = alg_names, 
               node_count = node_count, 
               num_of_tries = num_of_tries,
               specifics = not_all_circuits)