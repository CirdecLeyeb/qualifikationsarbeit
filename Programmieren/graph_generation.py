# -*- coding: utf-8 -*-
"""
Created on Fri Aug 12 16:17:40 2022

@author: cedri
"""
import networkx as nx
import numpy as np
import random as rd



def get_rand_weight_graph(n, p = 0.1, lowest_value = 0, highest_value = 5):
    rand_graph = nx.gnp_random_graph(n, p, directed=True)
    for (u,v) in rand_graph.edges:
        rand_graph[u][v]["f"] = 0
        rand_graph[u][v]["weight"] = np.random.uniform(lowest_value, highest_value)
    return rand_graph

def create_rand_network(n, p = 0.1, lowest_value = 0, highest_value = 5):
    G = nx.DiGraph()
    G.add_nodes_from(range(1,n))
    G.add_nodes_from(["s","t"])

    for _ in range(int(n*p)+1):
        to_s = rd.choice(range(1,n))
        while G.has_edge("s", to_s):
            to_s = rd.choice(range(1,n))
        G.add_edge("s", to_s, weight = np.random.uniform(lowest_value, highest_value), f = 0)
        from_t = rd.choice(range(1,n))
        while G.has_edge(from_t, "t"):
            from_t = rd.choice(range(1,n))
        G.add_edge(from_t, "t", weight = np.random.uniform(lowest_value, highest_value), f = 0)

    for _ in range(int(n**2*p)):
        u = rd.choice(list(G.nodes))
        v = rd.choice(list(G.nodes))
        while u == v or G.has_edge(u, v):
            u = rd.choice(list(G.nodes))
            v = rd.choice(list(G.nodes))
        G.add_edge(u,v, weight = np.random.uniform(lowest_value, highest_value), f = 0)
    G.graph["fixed_start"] = ("s", "t")
    return G
    
def create_rand_bipart_dir_network(n, p = 0.1, backwards_p = 0.3):
    G = nx.DiGraph()
    G.add_nodes_from(["s","t"])
    G.nodes["s"]["subset"] = 0
    G.nodes["t"]["subset"] = 3
    seq1 = range(1, int(n/2) + 1)
    seq2 = range(int(n/2) + 1, n + 1)
    G.add_nodes_from(seq1, subset = 1)
    G.add_nodes_from(seq2, subset = 2)

    for _ in range(int(n*p*0.5)+1):
        to_s = rd.choice(seq1)
        while G.has_edge("s", to_s):
            to_s = rd.choice(seq1)
        G.add_edge("s", to_s, weight = 1, f = 0)
        from_t = rd.choice(seq2)
        while G.has_edge(from_t, "t"):
            from_t = rd.choice(seq2)
        G.add_edge(from_t, "t", weight = 1, f = 0)

    for _ in range(int(n**2*p*0.5)):
        u = rd.choice(seq1)
        v = rd.choice(seq2)
        if rd.random() <= backwards_p:
            u = rd.choice(seq2)
            v = rd.choice(seq1)
        while G.has_edge(u, v):
            u = rd.choice(seq1)
            v = rd.choice(seq2)
            if rd.random() <= backwards_p:
                u = rd.choice(seq2)
                v = rd.choice(seq1)
        G.add_edge(u,v, weight = 1, f = 0)
    G.graph["fixed_start"] = ("s", "t")
    return G
        
def create_real_rand_bipart_dir_network(n, p = 0.1, num_first_set = None):
    num_first_set = num_first_set or int(n * (0.25 + rd.random()/2))
    G = nx.bipartite.random_graph(num_first_set, n - num_first_set + 1, p, seed = None, directed = True)
    G.add_nodes_from(["s","t"])
    G.nodes["s"]["subset"] = 0
    G.nodes["t"]["subset"] = 3
    G.remove_node(0)
    for i in range(1, num_first_set):
        G.nodes[i]["subset"] = 1
        if rd.random() <= p*0.5:
            G.add_edge("s", i)
    for i in range(num_first_set, len(G) - 1):
        G.nodes[i]["subset"] = 2
        if rd.random() <= p*0.5:
            G.add_edge(i, "t")
    for (u,v) in G.edges:
        G[u][v]["f"] = 0
        G[u][v]["weight"] = 1
    G.graph["bipartite_layout"] = True
    G.graph["fixed_start"] = ("s", "t")
    return G

            
def bipart_dir_network_from_couples (matching):
    G = nx.DiGraph()
    G.add_nodes_from([u for u, v in matching], subset = 1)
    G.add_nodes_from([v for u, v in matching], subset = 2)
    for (u, v) in matching:
        G.add_edge(u, v, weight = 1, f = 0)
        G.add_edge("s", u, weight = 1, f = 0)
        G.add_edge(v, "t", weight = 1, f = 0)
    G.nodes["s"]["subset"] = 0
    G.nodes["t"]["subset"] = 3
    G.graph["bipartite_layout"] = True
    G.graph["fixed_start"] = ("s", "t")
    return G

