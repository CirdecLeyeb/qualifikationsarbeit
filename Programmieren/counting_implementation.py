import networkx as nx
import queue
from collections import defaultdict
import operator

######### main_algorithms #########

def very_slow_ford_fulkerson (G, s = "s", t = "t", count = None):
    count = count or operation_counter()                      ###
    initResidGraph(G, count)
    path = find_path_with_res_DFS(G, s, t, count)
    while path:
        count.iteration(len(P))
        augment_along_Path_simplistic(G, path, count)
        initResidGraph(G, count)
        path = find_path_with_res_DFS(G, s, t, count)
    flow_sum = 0
    for v in G[s]:
        flow_sum = count.op("iadd", flow_sum, G[s][v]["f"])   ###
    return count, flow_sum

def Edmonds_Karp (G, s = "s", t = "t", count = None):
    count = count or operation_counter()                      ###
    initResidGraph(G, count)
    P = find_path_with_res_BFS(G, s, t, count)
    while P:
        count.iteration(len(P))
        augment_in_res_graph (G, P, count)
        P = find_path_with_res_BFS(G, s, t, count)
    return count, residual_graph_to_flow(G, s, t, count)
                
def dinic_nach_cherkassky_no_backtrack(G, s = "s", t = "t", count = None):
    count = count or operation_counter()                      ###
    initResidGraph(G, count)
    rank_all_dist_BFS(G, s, t, count)
    while count.op("lt", G.nodes[t]["dist"], float("inf")):   ###
        count.phase()
        augment_with_DFS_no_backtrack(G, s, t, count)
        rank_all_dist_BFS(G, s, t, count)
    return count, residual_graph_to_flow(G, s, t, count)
                
def dinic(G, s = "s", t = "t", count = None):
    count = count or operation_counter()                      ###
    initResidGraph(G, count)
    nodes_to_reset = count.func(set, G.nodes)                 ###
    rank_all_dist_BFS_smart(G, s, t, count, nodes_to_reset)
    while count.op("lt", G.nodes[t]["dist"], float("inf")):   ###
        count.phase()
        augment_with_DFS(G, s, t, count)
        rank_all_dist_BFS_smart(G, s, t, count, nodes_to_reset)
    return count, residual_graph_to_flow(G, s, t, count)
                
def dinic_nach_cherkassky_old(G, s = "s", t = "t", count = None):
    count = count or operation_counter()                      ###
    initResidGraph(G, count)
    rank_all_dist_BFS(G, s, t, count)
    while count.op("lt", G.nodes[t]["dist"], float("inf")):   ###
        count.phase()
        augment_with_DFS(G, s, t, count)
        rank_all_dist_BFS(G, s, t, count)
    return count, residual_graph_to_flow(G, s, t, count)
        
def preflow_push(G, s = "s", t = "t", count = None):
    count = count or operation_counter()                      ###
    initResidGraph(G, count)
    additional_flow = preflow_push_nach_KorteVygen(G, s, t, count)
    while count.op("gt", len(additional_flow), 0):            ###
        count.phase()
        for (u,v) in additional_flow:
            G[u][v]["res"] = count.op("isub", G[u][v]["res"], additional_flow[(u,v)])     ###
            G[v][u]["res"] = count.op("iadd", G[v][u]["res"], additional_flow[(u,v)])                ###
        additional_flow = preflow_push_nach_KorteVygen(G, s, t, count)
    return count, residual_graph_to_flow(G, s, t, count)





######### Auxiliary methods #########

def initResidGraph (G, count):
    for (u,v) in G.edges:
        if not count.op("contains", G[u][v], "f"):       ###
            G[u][v]["f"] = 0                             ###
        if not count.do(G, "has_edge", v, u):            ###
            count.do_param(G, "add_edge", v, u, weight = 0, f = 0, not_in_og_graph = True, res = G[u][v]["f"]) ###
        elif not "f" in G[v][u]:
            G[v][u]["f"] = 0
            G[v][u]["res"] = G[u][v]["f"]
        res = count.op("add", count.op("sub", G[u][v]["weight"], G[u][v]["f"]), G[v][u]["f"])            ###
        G[u][v]["res"] = count.get_max(0, res)           ###
    
def augment_along_Path_simplistic (G, P, count, val = None):
    path = count.func(list, count.do(nx.utils, "pairwise", P, count = len(P)), count = len(P))     ###
    if not val:
        val = count.func(min, [G[u][v]["res"] for u, v in path], count = len(path))      ###
    for u,v in path:
        G[u][v]["f"] = count.op("iadd", G[u][v]["f"],  count.get_max(0, count.op("sub", val, G[v][u]["f"])))      ###
        G[v][u]["f"] = count.get_max(0, count.op("sub", G[v][u]["f"], val))              ###
            
def find_path_with_res_DFS(G, s, t, count, current_path = None, visited = None):
    if not current_path:                                 ###
        current_path = []                                ###
    if not visited:
        visited = count.func(set)                        ###
    count.do(current_path, "append", s)                  ###
    count.do(visited, "add", s)                          ###
    if count.op("eq", s, t):                             ###
        return current_path
    
    for neighbor in G[s]:
        if not count.op("contains", visited, neighbor) and count.op("gt", G[s][neighbor]["res"], 0):         ###
            next_path = find_path_with_res_DFS(G, neighbor, t, count, current_path, visited)
            if next_path:
                return next_path
            else:
                count.do(current_path, "pop")

def find_path_with_res_BFS(G, s, t, count):
    Q = queue.Queue()                                    ###
    count.do(Q, "put", s)                                ###
    pred = {s : None}                                    ###
    while not count.do(Q, "empty"):                      ###
        u = count.do(Q, "get", 1)                        ###
        for v in G[u]:
            if not count.op("contains", pred, v) and count.op("gt", G[u][v]["res"], 0):     ###
                pred[v] = u
                count.do(Q, "put", v)                    ###
                if count.op("eq", v, t):                 ###
                    Q = queue.Queue()
    if count.op("contains", pred, t):                    ###
        current = t
        path = []
        while count.op("ne", current, None):             ###
            count.do(path, "append", current)            ###
            current = pred[current]                      ###
        count.do(path, "reverse", count = len(path))     ###
        return path
    
def augment_in_res_graph (G, P, count):
    path = count.func(list, count.do(nx.utils, "pairwise", P, count = len(P)), count = len(P))     ###
    val = count.func(min, [G[u][v]["res"] for u, v in path], count = len(path))           ###
    for (u,v) in path:
        G[u][v]["res"] = count.get_max(0, count.op("sub", G[u][v]["res"], val))         ###
        G[v][u]["res"] = count.op("iadd", G[v][u]["res"], val)                          ###

def rank_all_dist_BFS(G, s, t, count):
    visited = {s}
    for v in G:
        G.nodes[v]["dist"] = float("inf")
    G.nodes[s]["dist"] = 0
    Q = queue.Queue()
    count.do(Q, "put", s)                                ###
    while not count.do(Q, "empty"):                      ###
        u = count.do(Q, "get", 1)                        ###
        current_dist = G.nodes[u]["dist"]
        for v in G[u]:
            if not count.op("contains", visited, v) and count.op("gt", G[u][v]["res"], 0):           ###
                G.nodes[v]["dist"] = count.op("add", current_dist, 1)                                ###
                count.do(visited, "add", v)              ###
                count.do(Q, "put", v)                    ###
                if count.op("eq", v, t):                 ###
                    return

def augment_with_DFS_no_backtrack(G, current, t, count, current_path = None):
    if not current_path:
        current_path = []
    for next_node in G[current]:
        if (count.op("eq", G.nodes[next_node]["dist"],  G.nodes[current]["dist"] + 1) and 
                                     count.op("gt", G[current][next_node]["res"], 0)):    ###
            count.do(current_path, "append", (current, next_node))                      ###
            if count.op("eq", next_node, t):             ###
                eps = count.func(min, [G[u][v]["res"] for u, v in current_path], count = len(current_path)) ###
                count.iteration()
                for (u,v) in current_path:
                    G[u][v]["res"] = count.op("isub", G[u][v]["res"], eps)                ###
                    G[v][u]["res"] = count.op("iadd", G[v][u]["res"], eps)                ###
                if current_path:
                    count.do(current_path, "pop")        ###
            else:
                augment_with_DFS_no_backtrack(G, next_node, t, count, current_path)
                if current_path:
                    count.do(current_path, "pop")        ###

def rank_all_dist_BFS_smart(G, s, t, count, nodes_to_reset = []):
    for n in nodes_to_reset:
        G.nodes[n]["dist"] = float("inf")
    G.nodes[s]["dist"] = 0
    nodes_to_reset = set()
    Q = queue.Queue()
    count.do(Q, "put", s)                                ###
    while not count.do(Q, "empty"):                      ###
        u = count.do(Q, "get", 1)                        ###
        for v in G[u]:
            if count.op("eq", G.nodes[v]["dist"], float("inf")) and count.op("gt", G[u][v]["res"], 0):   ###
                G.nodes[v]["dist"] = count.op("add", G.nodes[u]["dist"], 1)                              ###
                count.do(Q, "put", v)                    ###
                count.do(nodes_to_reset, "add", v)       ###
                if count.op("eq", v, t):                 ###
                    return

def augment_with_DFS(G, current, t, count, current_path = None):
    if not current_path:
        current_path = [current]
    if count.op("eq", current, t):                       ###
        edges = count.func(list, count.do(nx.utils, "pairwise", current_path, 
                                          count = len(current_path)), count = len(current_path))     ###
        eps = count.func(min, [G[u][v]["res"] for u, v in edges], count = len(edges))###
        count.iteration()
        backtracked = False
        for (u,v) in edges:
            G[u][v]["res"] = count.op("isub", G[u][v]["res"], eps)                  ###
            G[v][u]["res"] = count.op("iadd", G[v][u]["res"], eps)                  ###
            if not backtracked and count.op("eq", G[u][v]["res"], 0):               ###
                current = u
                while count.op("ne", count.do(current_path, "pop"), v):             ###
                    backtracked = True
        return current
    for next_node in G[current]:
        if (count.op("eq", G.nodes[next_node]["dist"], G.nodes[current]["dist"] + 1) and 
                                    count.op("gt", G[current][next_node]["res"], 0)):               ###
            count.do(current_path, "append", next_node)  ###
            jump = augment_with_DFS(G, next_node, t, count, current_path)
            if count.op("ne", jump, current):            ###
                return jump
    if count.op("gt", len(current_path), 1):             ###
            count.do(current_path, "pop")                ###
            return current_path[-1]

def residual_graph_to_flow(G, s, t, count):
    for (u,v) in G.edges:
        G[u][v]["f"] = count.get_max(0, count.op("sub", G[u][v]["weight"], G[u][v]["res"]))           ###
    flow_sum = 0
    for v in G[s]:
        flow_sum = count.op("iadd", flow_sum, G[s][v]["f"])                                          ###
    return flow_sum

def get_topo_order(G, s, t, count):
    topo_order = []
    successor = {s : []}
    data_struct = {s : [0, []]}
    current_level = {s}
    while current_level:
        next_predecessor = defaultdict(lambda : [])
        next_level = set()
        for u in current_level:
            for v in G[u]:
                if count.op("gt", G[u][v]["res"], 0) and not count.op("contains", data_struct, v):   ###
                    count.do(next_level, "add", v)                                                   ###
                    count.do(next_predecessor[v], "append", u)                                       ###
        if t in next_level:
            next_level = [t]
        for v in next_level:
            data_struct[v] = [0, []]
            successor[v] = []
            count.do(topo_order, "append", v)            ###
            for u in next_predecessor[v]:
                count.do(successor[u], "append", v)      ###
        if count.op("eq", next_level, [t]):              ###
            count.do(topo_order, "pop")                  ###
            return topo_order, successor, data_struct
        current_level = next_level
    return -1, -1, -1
                
def init_preflow_push(G, s, t, count):
    topo_order, successor, data_struct = get_topo_order(G, s, t, count)
    temp_flow = defaultdict(lambda : 0)
    if count.op("eq", topo_order, -1):                   ###
        return [], [], [], []
    for v in successor[s]:
        f_e = G[s][v]["res"]
        temp_flow[(s, v)] = f_e
        data_struct[v][0] = f_e
        count.do(data_struct[v][1], "append", (s, f_e))  ###
    return topo_order, successor, data_struct, temp_flow

def get_last_active_node(topo_order, data_struct, count):
    for i in range(len(topo_order), 0, -1):
        u = topo_order[i-1]
        if count.op("gt", data_struct[u][0], 0):         ###
            return u
    return None
        
def preflow_push_nach_KorteVygen(G, s, t, count):
    topo_order, successor, data_struct, temp_flow = init_preflow_push(G, s, t, count)
    done = set()
    if temp_flow:
        while True:
            for u in topo_order:
                if count.op("gt", data_struct[u][0], 0):                                                             ###
                    for v in successor[u]:
                        if count.op("lt", temp_flow[(u,v)], G[u][v]["res"]) and not count.op("contains", done, v):   ###
                            delta = count.get_min(count.op("sub", G[u][v]["res"], temp_flow[(u,v)]), data_struct[u][0])        ###
                            temp_flow[(u,v)] = count.op("iadd", temp_flow[(u,v)], delta)                             ###
                            data_struct[u][0] = count.op("isub", data_struct[u][0], delta)                           ###
                            data_struct[v][0] = count.op("iadd", data_struct[v][0], delta)                           ###
                            count.do(data_struct[v][1], "append", (u, delta))                                        ###
                            if count.op("eq", data_struct[u][0], 0):                                                 ###
                                break
            last_active_v = get_last_active_node(topo_order, data_struct, count)
            if count.op("eq", last_active_v, None):                                                                  ###
                break
            while count.op("gt", data_struct[last_active_v][0], 0):                                                  ###
                u, old_delta = count.do(data_struct[last_active_v][1], "pop")                                        ###
                delta = count.get_min(old_delta, data_struct[last_active_v][0])                                      ###
                temp_flow[(u, last_active_v)] = count.op("isub", temp_flow[(u, last_active_v)], delta)               ###
                data_struct[u][0] = count.op("iadd", data_struct[u][0], delta)                                       ###
                data_struct[last_active_v][0] = count.op("isub", data_struct[last_active_v][0], delta)               ###
                if count.op("lt", data_struct[last_active_v][0], 1e-14):                                             ###
                    data_struct[last_active_v][0] = 0
                count.do(done, "add", last_active_v)                                                                 ###
    return temp_flow

def reset_Graph(G):
    for (u,v) in G.edges:
        if "weight" in G[u][v]:
            if "res" in G[u][v]:
                del G[u][v]["res"]
            if "f" in G[u][v]:
                G[u][v]["f"] = 0
        else:
            G.remove_edge(u,v)    
    for n, data in G.nodes.items():
        for entry in [d for d in data]:
            if entry != "subset":
                del G.nodes[n][entry]
                


class operation_counter():
    def __init__(self):
        self.ops = defaultdict(int)
        
    def __str__(self):
        sorted_outcome = {}
        sorted_outcome = self.summarize()
        return str(sorted_outcome)
        
    def __repr__(self):
        return str(self)
    
    def op(self, func, *param):
        return self.do(operator, func, *param)
        
    def do(self, obj, func, *param, count = 1):
        self.ops[func] += count
        if len(param) == 0:
            return getattr(obj, func)()
        return getattr(obj, func)(*param)
        
    def do_param(self, obj, func, *param, **named_param):
        self.ops[func] += 1
        if len(param) == 0:
            return getattr(obj, func)()
        return getattr(obj, func)(*param, **named_param)
        
    def iteration(self, path_len = None):
        if path_len:
            if not "current_path_len" in self.ops or path_len != self.ops["current_path_len"]:
                self.ops["phases"] += 1
                self.ops["current_path_len"] = path_len
        self.ops["its"] += 1
        
    def phase(self):
        self.ops["phases"] += 1
        
    def func(self, funct, *param, count = 1):
        self.ops[funct] += count
        if len(param) == 0:
            return funct()
        return funct(*param)
        
    def get_max(self, a, b):
        self.ops["get_max"] += 1
        return max(a, b)
        
    def get_min(self, a, b):
        self.ops["get_min"] += 1
        return min(a, b)
    
    def summarize(self):
        sorted_outcome = {}
        sorted_outcome["Arithm. Operation"] = (self.ops['sub'] + 
                                        self.ops['add'] + 
                                        self.ops['iadd'] + 
                                        self.ops['isub'])
        sorted_outcome["Speicherzugriff"] = (self.ops['contains'] + 
                                        self.ops['has_edge'] + 
                                        self.ops['add_edge'])
        sorted_outcome["Speicherzugriff"] += (self.ops['put'] + 
                                        self.ops['empty'] + 
                                        self.ops["get"])
        sorted_outcome["Vergleich"] = (self.ops['gt'] + 
                                        self.ops['eq'] + 
                                        self.ops['ne'] + 
                                        self.ops['lt'] +
                                        self.ops['get_min'] +
                                        self.ops['get_max'])
        sorted_outcome["Speicherzugriff"] += (self.ops['append'] + 
                                        self.ops['pop'])
        sorted_outcome["Speicherzugriff"] += (self.ops['reverse'] +
                                        self.ops['pairwise'])
        sorted_outcome["Vergleich"] += self.ops['<built-in function min>']
        sorted_outcome["phases_iterations"] = (self.ops['phases'], self.ops["its"])
        return sorted_outcome        
        
        
        
        
        
        

