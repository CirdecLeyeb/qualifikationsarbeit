import networkx as nx
import numpy as np
import random as rd
from collections import defaultdict

import copy
import os, time
import counting_implementation as count
import sensible_implementation as impl

def get_dict_with_sizes():
    with open("data\\circuits\\size_overview.txt", "r") as file:
        d = eval(file.read())
    return d

def bipartition_incorrect(weight_Graph, r, eps, weight_X, G, s, t):
    if weight_Graph*r*(1+eps) < 1 + len(G.nodes[s]["contraction"]):
        return False
    elif weight_Graph*r*(1-eps) > weight_X:
        return s
    elif weight_X > weight_Graph*r*(1+eps):
        return t
    return False
    
def weight(X, G):
    out = len([n for n in X if "is_gate" in G.nodes[n]])
    for n in X:
        if "contraction" in G.nodes[n]:
            out += len(G.nodes[n]["contraction"])
    return out
    
def get_a_neighbor(G, n, direction, to_ignore = None, to_avoid = None):
    if direction == "out":
        edges = G.out_edges(nbunch=n, data="not_in_og_graph", default=False)
        relevant_nodes = [v for u,v,is_added_edge in edges if not is_added_edge and v != to_ignore]
    elif direction == "in":
        edges = G.in_edges(nbunch=n, data="not_in_og_graph", default=False)
        relevant_nodes = [u for u,v,is_added_edge in edges if not is_added_edge and u != to_ignore]
    weights = None
    if to_avoid:
        weights = [1 if node == to_avoid else 10 for node in relevant_nodes]
    return rd.choices(relevant_nodes, weights=weights)[0]

def apply_alg(flow_alg, G, s, t, count):
    if count:
        return flow_alg(G, s, t, count)
    else:
        flow = flow_alg(G, s, t)
    if not type(flow) is tuple:
        flow = (None, flow)
    return flow

def collapse_X(G, s, t, X, bipartition_incorrectness):
    if bipartition_incorrectness == "skip_first":
        return
    if not bipartition_incorrectness in X:
        X = {n for n in G.nodes if not n in X}
    X = {n for n in X if "is_gate" in G.nodes[n] and not n in {s,t}}
    for n in X:
        contract_correctly(G, bipartition_incorrectness, n)

def collapse_another_node(G, s, t, C, bipartition_incorrectness):
    if bipartition_incorrectness == "skip_first":
        return
    chosen_net, = rd.choices(C, weights=[2*len(G[net[1]]) for net in C])
    if bipartition_incorrectness == s:
        v = get_a_neighbor(G, chosen_net[1], "out", to_ignore = s, to_avoid = t)
    elif bipartition_incorrectness == t:
        v = get_a_neighbor(G, chosen_net[0], "in", to_ignore = t, to_avoid = s)
        if v == s:
            bipartition_incorrectness = s
            v = t
    contract_correctly(G, bipartition_incorrectness, v)

def contract_correctly(G, u, v):
    for in_node, v, f in G.in_edges(nbunch=v, data="f", default=0):
        if u in G[in_node] and f > 0:
            G[in_node][u]["f"]   += f
            G[in_node][u]["res"] -= f
            G[u][in_node]["res"] += f
    for v, out_node, f in G.out_edges(nbunch=v, data="f", default=0):
        if out_node in G[u] and f > 0:
            G[u][out_node]["f"]   += f
            G[u][out_node]["res"] -= f
            G[out_node][u]["res"] += f
    if "contraction" in G.nodes[v]:
        if not "contraction" in G.nodes[u]:
            G.nodes[u]["contraction"] = {}
        G.nodes[u]["contraction"].update(G.nodes[v]["contraction"])
    return nx.contracted_nodes(G, u, v, self_loops=False, copy=False)

def calc_net_cut(G, bipartition):
    A, B = bipartition
    cut_nets = set()
    for n in G:
        if n.endswith("n2"):
            connected_gates = {v for v in G[n] if "is_gate" in G.nodes[v]}
            if (connected_gates & A) and (connected_gates & B):
                cut_nets.add(n)
    return cut_nets

def og_flow_balanced_bipartition(G, flow_alg, r, eps, count = None, s = None, t = None):
    if r > 0.5:
        r = 1-r
    if not s:
        s, t = rd.sample([n for n in G if "is_gate" in G.nodes[n]], k = 2)
    X = {s}
    C = None
    weight_X = weight(X, G)
    weight_Graph = len([n for n in G if "is_gate" in G.nodes[n]])
    bipartition_incorrectness = "skip_first"
    count = None
    
    problem_script = []
    G.nodes[s]["contraction"] = {}
    G.nodes[t]["contraction"] = {}
    while bipartition_incorrectness:
        problem_script.append(("s-t", s, t))
        collapse_X(G, s, t, X, bipartition_incorrectness, problem_script)
        collapse_another_node(G, s, t, C, bipartition_incorrectness, problem_script)
        if not check.flow_correctness(G, s, t)[0]:
            print("problem!")
            return "\n".join([str(s) for s in problem_script])
        if t in G.nodes[s]["contraction"]:
            t = rd.choice([n for n in G if "is_gate" in G.nodes[n] and n != s])
            G.nodes[t]["contraction"] = {}
        count, flow = apply_alg(flow_alg, G, s, t, count)
        X, C_tmp = impl.find_min_cut_tuple(G, s)
        C = [(u,v) for u,v in C_tmp if G[u][v]["f"] > 0]
        weight_X = weight(X, G)
        bipartition_incorrectness = bipartition_incorrect(weight_Graph, r, eps, weight_X, G, s, t)
    bipartition = [set(G.nodes[s]["contraction"]), set(G.nodes[t]["contraction"])]
    if weight_Graph*r*(1+eps) < 1 + len(G.nodes[s]["contraction"]):
        bipartition[0].add(s)
        bipartition[1] = set(n for n in G if "is_gate" in G.nodes[n] and not n in bipartition[0])
        return False, bipartition, count
    for v in [n for n in G if "is_gate" in G.nodes[n]]:
        bipartition[int(not v in X)].add(v)
    return True, bipartition, count

def calculating(flow_alg, OG, s = None, t = None):
    G = copy.deepcopy(OG)
    s, t = rd.sample([n for n in G if "is_gate" in G.nodes[n]], k = 2)
    time_passed = 0
    r, eps = 0.5, 0.1
    X = {s}
    C = None
    weight_X = weight(X, G)
    weight_Graph = len([n for n in G if "is_gate" in G.nodes[n]])
    bipartition_incorrectness = "skip_first"
    G.nodes[s]["contraction"] = {}
    G.nodes[t]["contraction"] = {}
    while bipartition_incorrectness:
        collapse_X(G, s, t, X, bipartition_incorrectness)
        collapse_another_node(G, s, t, C, bipartition_incorrectness)
        if t in G.nodes[s]["contraction"]:
            t = rd.choice([n for n in G if "is_gate" in G.nodes[n] and n != s])
            G.nodes[t]["contraction"] = {}
        start = time.time()
        flow_alg(G, s, t)
        time_passed += time.time() - start
        X, C_tmp = impl.find_min_cut_tuple(G, s)
        C = [(u,v) for u,v in C_tmp if G[u][v]["f"] > 0]
        weight_X = weight(X, G)
        bipartition_incorrectness = bipartition_incorrect(weight_Graph, r, eps, weight_X, G, s, t)
    if weight_Graph*r*(1+eps) < 1 + len(G.nodes[s]["contraction"]):
        del G
        return False, time_passed
    del G
    return True, time_passed

def counting(flow_alg, OG, s = None, t = None):
    G = copy.deepcopy(OG)
    s, t = rd.sample([n for n in G if "is_gate" in G.nodes[n]], k = 2)
    counter = count.operation_counter()
    r, eps = 0.5, 0.1
    X = {s}
    C = None
    weight_X = weight(X, G)
    weight_Graph = len([n for n in G if "is_gate" in G.nodes[n]])
    bipartition_incorrectness = "skip_first"
    G.nodes[s]["contraction"] = {}
    G.nodes[t]["contraction"] = {}
    while bipartition_incorrectness:
        collapse_X(G, s, t, X, bipartition_incorrectness)
        collapse_another_node(G, s, t, C, bipartition_incorrectness)
        if t in G.nodes[s]["contraction"]:
            t = rd.choice([n for n in G if "is_gate" in G.nodes[n] and n != s])
            G.nodes[t]["contraction"] = {}
        flow_alg(G, s, t, counter)
        X, C_tmp = impl.find_min_cut_tuple(G, s)
        C = [(u,v) for u,v in C_tmp if G[u][v]["f"] > 0]
        weight_X = weight(X, G)
        bipartition_incorrectness = bipartition_incorrect(weight_Graph, r, eps, weight_X, G, s, t)
    if weight_Graph*r*(1+eps) < 1 + len(G.nodes[s]["contraction"]):
        del G
        return False, counter.summarize()
    del G
    return True, counter.summarize()