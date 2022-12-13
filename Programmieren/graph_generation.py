# -*- coding: utf-8 -*-
"""
Created on Fri Aug 12 16:17:40 2022

@author: cedri
"""
import networkx as nx
import numpy as np
import random as rd
import csv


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

def get_simple_modules(*keywrds):
    if keywrds[0] == "uni":
        uni_modules = ["Ana I", "Ana II", "Ana III", "LA I", "LA II", "NumA I", "NumA II", "NumA III"]
        if keywrds[1] > len(uni_modules):
            tmp_list = uni_modules
            for i in range(0,int(keywrds[1]/len(uni_modules))):
                tmp_list += [f"{s}_{i+1}" for s in uni_modules]
            uni_modules = tmp_list
        return rd.sample(uni_modules, keywrds[1])
    else:
        return [f"Meeting Team {chr(i)}" for i in range(65, rd.randint(70,91))]
    
def get_simple_time_slots(number):
    return ["8:30", "10:30", "12:30", "14:30", "16:30"][:number]
    
def get_simple_locations(*keywrds):
    if keywrds[0] == "CARL":
        return rd.sample([f"H{str(i).rjust(2,'0')}" for i in range(1,12)] + [f"S{str(i).rjust(2,'0')}" for i in range(1,17)], keywrds[1])
    return [f"Room {chr(i)}" for i in range(65, rd.randint(68,75))]
                      

def simplest_scheduling_network (modules = ["uni", 5], time_slots = 3, locations = ["CARL", 3]):
    modules = get_simple_modules(*modules)
    time_slots = get_simple_time_slots(time_slots)
    locations = get_simple_locations(*locations)
    loc_time = [(x,y) for x in locations for y in time_slots]
    
    G = nx.DiGraph()    
    G.add_nodes_from(modules, subset = 1)
    G.add_nodes_from(loc_time, subset = 2)
    
    for u in modules:
        G.add_edge("s", u, weight = 1, f = 0)
        for v in loc_time:
            G.add_edge(u, v, weight = 1, f = 0)
    for v in loc_time:
        G.add_edge(v, "t", weight = 1, f = 0)
    G.nodes["s"]["subset"] = 0
    G.nodes["t"]["subset"] = 3
    G.graph["bipartite_layout"] = True
    G.graph["fixed_start"] = ("s", "t")
    return G
    
def get_modules(*keywrds):
    if keywrds[0] == "uni":
        module_names = ["Ana I", "Ana II", "Ana III", "LA I", "LA II", "NumA I", "NumA II", "NumA III"]
        if keywrds[1] > len(module_names):
            tmp_list = module_names
            for i in range(0,int(keywrds[1]/len(module_names))):
                tmp_list += [f"{s}_{i+1}" for s in module_names]
            module_names = tmp_list
        module_names = rd.sample(module_names, keywrds[1])
        out = []
        for name in module_names:
            vorl_termine_pro_woche = int(rd.random() + keywrds[2])
            teilnehmerzahl = rd.randint(keywrds[3][0], keywrds[3][1])
            sonderwunsch = int(rd.random() + keywrds[4])
            out.append((name, vorl_termine_pro_woche, teilnehmerzahl, sonderwunsch))
            if rd.random() < keywrds[5]:
                out.append((name + "_uebung", 1, teilnehmerzahl, sonderwunsch))
        return out
    else:
        return [f"Meeting Team {chr(i)}" for i in range(65, rd.randint(70,91))]

def get_all_time_slots(weekdays = 5, distribution = 3):
    all_week = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    if type(weekdays) is int:
        weekdays = all_week[:weekdays]
    all_time_slots = ["8:30", "10:30", "12:30", "14:30", "16:30", "18:30"]
    if type(distribution) is int:
        time_slots = all_time_slots[:distribution]
        weekday_to_slots = {weekday : [weekday + "_" + t for t in time_slots] for weekday in weekdays}
    elif type(distribution) is dict:
        weekday_to_slots = {weekday : [weekday + "_" + t for t in distribution[weekday]] for weekday in distribution}
    all_slots_accumulated = [] 
    for weekday in weekday_to_slots:
        all_slots_accumulated += weekday_to_slots[weekday]
    return weekday_to_slots, all_slots_accumulated

def get_locations(*keywrds):
    with open('data/hoersaele.csv', 'r') as read_obj:
        csv_reader = csv.reader(read_obj)
        all_rooms = list(csv_reader) 
    if type(keywrds[0]) is int:
        return rd.sample(all_rooms, keywrds[0])
    
    
def complicated_scheduling_network (modules = ["uni", 8, 1.7, (40, 600), 0.2, 0.8], week_time_slots = [5, 3], locations = [4]):
    modules = get_modules(*modules)
    weekday_to_slots, all_slots_accumulated = get_all_time_slots(*week_time_slots)
    locations = get_locations(*locations)
       
    G = nx.DiGraph()    
    G.add_nodes_from([x[0] for x in modules], subset = 1)
    G.add_nodes_from([(x[0],y) for x in modules for y in weekday_to_slots], subset = 2)
    G.add_nodes_from([(room[0], slot) for room in locations for slot in all_slots_accumulated], subset = 3)
    
    for u in modules:
        G.add_edge("s", u[0], weight = u[1], f = 0)
        for weekday in weekday_to_slots:
            G.add_edge(u[0], (u[0], weekday), weight = 1, f = 0)
        for room in locations:
            if u[2] <= int(room[1]) and u[3] <= int(room[2]):
                for weekday in weekday_to_slots:
                    for slot in weekday_to_slots[weekday]:
                        G.add_edge((u[0], weekday), (room[0], slot), weight = 1, f = 0)
    for room in locations:
        for slot in all_slots_accumulated:
            G.add_edge((room[0], slot), "t", weight = 1, f = 0)
    G.nodes["s"]["subset"] = 0
    G.nodes["t"]["subset"] = 4
    G.graph["bipartite_layout"] = True
    G.graph["fixed_start"] = ("s", "t")
    return G
    