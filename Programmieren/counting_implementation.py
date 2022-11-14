import networkx as nx
import queue
from collections import defaultdict

class op_count():
    def __init__(self):
        self.ops = defaultdict(int)
        
    def __str__(self):
        return str(self.ops)
        
    def __repr__(self):
        return str(self)
        
    def add_to_count(self, to_Add):
        self.ops["unordered"] += to_Add
        
    def assign(self, to_Assign):
        self.ops["assignement"] += 1
        return to_Assign
        
    def noop(self, obj):
        self.ops["noop"] += 1
        return obj
        
    def append(self, l, to_Append):
        l.append(to_Append)
        self.ops["append"] += 1
        
    def other_op(self, obj, func, param):
        self.ops[func] += 1
        return getattr(obj, func)(param)
        
    def add(self, base, to_Add):
        base += to_Add
        self.i += 1
        
    def smaller(self, a, b):
        self.ops["comp"] += 1
        return a < b
        
    def greater(self, a, b):
        self.ops["comp"] += 1
        return a > b
        
    def seq(self, a, b):
        self.ops["comp"] += 1
        return a <= b
        
    def eq(self, a, b):
        self.ops["comp"] += 1
        return a == b
        
    def leq(self, a, b):
        self.ops["comp"] += 1
        return a >= b
        
    def in_set(self, a, b):
        self.ops["containing"] += 1
        return a in b
        
    def get_max(self, a, b):
        self.i += 1
        return max(a, b)


######### main_algorithms #########

def very_slow_ford_fulkerson (G, s = "s", t = "t"):
    op_c = op_count()
    initResidGraph(G, op_c)
    path = find_path_with_res_DFS(G, s, t, op_c)
    while path:
        augment_along_Path_simplistic(G, op_c, path)
        initResidGraph(G, op_c)
        path = find_path_with_res_DFS(G, s, t, op_c)
    flow_sum = 0
    for v in G[s]:
        flow_sum = op_c.noop(G[s][v]["f"])
    return op_c, flow_sum

def simple_Edmonds_Karp (G, s = "s", t = "t"):
    op_c = op_count()
    initResidGraph(G, op_c)
    P = find_path_with_res_BFS(G, s, t, op_c)
    while P:
        augment_in_res_graph (G, P, op_c)
        P = find_path_with_res_BFS(G, s, t, op_c)
    return op_c, residual_graph_to_flow(G, s, t, op_c)
                
def dinic_nach_cherkassky_no_backtrack(G, s = "s", t = "t"):
    op_c = op_count()
    initResidGraph(G, op_c)
    rank_all_dist_BFS(G, s, t, op_c)
    while op_c.smaller(G.nodes[t]["dist"], float("inf")):
        augment_with_DFS_no_backtrack(G, s, t, op_c)
        rank_all_dist_BFS(G, s, t, op_c)
    return op_c, residual_graph_to_flow(G, s, t, op_c)
                
def dinic_nach_cherkassky(G, s = "s", t = "t"):
    op_c = op_count()
    initResidGraph(G, op_c)
    nodes_to_reset = set(G.nodes)
    rank_all_dist_BFS_smart(G, s, t, op_c, nodes_to_reset)
    while op_c.smaller(G.nodes[t]["dist"], float("inf")):
        augment_with_DFS(G, s, t, op_c)
        rank_all_dist_BFS_smart(G, s, t, op_c, nodes_to_reset)
    return op_c, residual_graph_to_flow(G, s, t, op_c)
                
def dinic_nach_cherkassky_old(G, s = "s", t = "t"):
    op_c = op_count()
    initResidGraph(G, op_c)
    rank_all_dist_BFS(G, s, t, op_c)
    while op_c.smaller(G.nodes[t]["dist"], float("inf")):
        augment_with_DFS(G, s, t, op_c)
        rank_all_dist_BFS(G, s, t, op_c)
    return op_c, residual_graph_to_flow(G, s, t, op_c)
        
def max_flow_by_preflow_push(G, s = "s", t = "t"):
    op_c = op_count()
    initResidGraph(G, op_c)
    additional_flow = preflow_push_nach_KorteVygen(G, s, t, op_c)
    while op_c.greater(len(additional_flow), 0):
        for (u,v) in additional_flow:
            G[u][v]["res"] -= op_c.noop(additional_flow[(u,v)])
            G[v][u]["res"] += op_c.noop(additional_flow[(u,v)])
        additional_flow = preflow_push_nach_KorteVygen(G, s, t, op_c)
    return residual_graph_to_flow(G, s, t, op_c)





######### Auxiliary methods #########

def initResidGraph (G, op_c):
    for (u,v) in G.edges:
        if not op_c.in_set("f", G[u][v]):
            G[u][v]["f"] = op_c.assign(0)
        if not op_c.noop(G.has_edge(v, u)):
            G.add_edge(v, u, weight = 0, f = 0, not_in_og_graph = True, res = G[u][v]["f"])
        res = op_c.assign(G[u][v]["weight"] - G[u][v]["f"] + G[v][u]["f"])
        G[u][v]["res"] = op_c.get_max(0, res)
    
def augment_along_Path_simplistic (G, P, op_c, val = None):
    path = op_c.assign(list(nx.utils.pairwise(P)))
    op_c.add_to_count(len(path))
    if not val:
        val = min([G[u][v]["res"] for u, v in path])
        op_c.add_to_count(len(path))
    for u,v in path:
        G[u][v]["f"] += op_c.noop(val)
        G[v][u]["f"] = op_c.get_max(0, G[v][u]["f"] - val)
            
def find_path_with_res_DFS(G, s, t, op_c, current_path = None):
    if not op_c.noop(current_path):
        current_path = op_c.assign([])
    op_c.add(current_path, [s])
    if op_c.eq(s, t):
        return current_path
    
    for neighbor in G[s]:
        if not op_c.in_set(neighbor, current_path) and op_c.greater(G[s][neighbor]["res"], 0):
            next_path = op_c.assign(find_path_with_res_DFS(G, neighbor, t, op_c, current_path))
            if next_path:
                return next_path
            else:
                current_path.pop()

def find_path_with_res_BFS(G, s, t, op_c):
    Q = op_c.assign(queue.Queue())
    op_c.other_op(Q, "put", s)
    pred = op_c.assign({s : None})
    while not Q.empty():
        u = op_c.other_op(Q, "get", 1)
        for v in G[u]:
            if not op_c.in_set(v, pred) and op_c.greater(G[u][v]["res"], 0):
                pred[v] = op_c.assign(u)
                op_c.other_op(Q, "put", v)
                if v == t:
                    Q = op_c.assign(queue.Queue())
    if op_c.in_set(t, pred):
        current = op_c.assign(t)
        path = op_c.assign([])
        while not op_c.eq(current, None):
            op_c.append(path, current)
            current = op_c.assign(pred[current])
        path.reverse()
        op_c.add_to_count(len(path))
        return path
    
def augment_in_res_graph (G, P, op_c):
    path = op_c.assign(list(nx.utils.pairwise(P)))
    val = op_c.assign(min([G[u][v]["res"] for u, v in path]))
    op_c.add_to_count(2*len(path))
    for (u,v) in path:
        G[u][v]["res"] = op_c.assign(max(0, G[u][v]["res"] - val))
        G[v][u]["res"] += op_c.noop(val)

def rank_all_dist_BFS(G, s, t, op_c):
    visited = op_c.assign({s})
    for v in G:
        G.nodes[v]["dist"] = op_c.assign(float("inf"))
    G.nodes[s]["dist"] = op_c.assign(0)
    Q = op_c.assign(queue.Queue())
    op_c.other_op(Q, "put", s)
    while not Q.empty():
        u = op_c.other_op(Q, "get", 1)
        current_dist = op_c.assign(G.nodes[u]["dist"])
        for v in G[u]:
            if not op_c.in_set(v, visited) and op_c.greater(G[u][v]["res"], 0):
                G.nodes[v]["dist"] = op_c.assign(current_dist + 1)
                op_c.other_op(visited, "add", v)
                op_c.other_op(Q, "add", v)
                if v == t:
                    return

def augment_with_DFS_no_backtrack(G, current, t, op_c, current_path = None):
    if not op_c.noop(current_path):
        current_path = op_c.assign([])
    for next_node in G[current]:
        if op_c.eq(G.nodes[next_node]["dist"],  G.nodes[current]["dist"] + 1) and op_c.greater(G[current][next_node]["res"] > 0):
            op_c.add(current_path, [(current, next_node)])
            if op_c.eq(next_node, t):
                eps = min(G[u][v]["res"] for u,v in current_path)
                op_c.add_to_count(len(current_path))
                for (u,v) in current_path:
                    G[u][v]["res"] -= op_c.noop(eps)
                    G[v][u]["res"] += op_c.noop(eps)
                if current_path:
                    current_path.pop()
            else:
                augment_with_DFS_no_backtrack(G, next_node, t, op_c, current_path)
                if current_path:
                    current_path.pop()

def rank_all_dist_BFS_smart(G, s, t, op_c, nodes_to_reset = []):
    for n in nodes_to_reset:
        G.nodes[n]["dist"] = op_c.assign(float("inf"))
    G.nodes[s]["dist"] = op_c.assign(0)
    nodes_to_reset = op_c.assign(set())
    Q = op_c.assign(queue.Queue())
    op_c.other_op(Q, "put", s)
    while not Q.empty():
        u = op_c.other_op(Q, "get", 1)
        for v in G[u]:
            if op_c.eq(G.nodes[v]["dist"], float("inf")) and op_c.greater(G[u][v]["res"], 0):
                G.nodes[v]["dist"] = op_c.assign(G.nodes[u]["dist"] + 1)
                op_c.other_op(Q, "put", v)
                op_c.other_op(nodes_to_reset, "add", v)
                if op_c.eq(v, t):
                    return

def augment_with_DFS(G, current, t, op_c, current_path = None):
    if not current_path:
        current_path = op_c.assign([current])
    if op_c.eq(current, t):
        edges = list(nx.utils.pairwise(current_path))
        eps = min(G[u][v]["res"] for u,v in edges)
        op_c.add_to_count(2*len(current_path))
        backtracked = op_c.assign(False)
        for (u,v) in edges:
            G[u][v]["res"] -= op_c.noop(eps)
            G[v][u]["res"] += op_c.noop(eps)
            if op_c.noop(not backtracked) and op_c.eq(G[u][v]["res"], 0):
                current = op_c.assign(u)
                while op_c.neq(current_path.pop(), v):
                    backtracked = op_c.assign(True)
        return current
    for next_node in G[current]:
        if op_c.eq(G.nodes[next_node]["dist"], G.nodes[current]["dist"] + 1) and op_c.greater(G[current][next_node]["res"], 0):
            op_c.noop(current_path.append(next_node))
            jump = op_c.assign(augment_with_DFS(G, next_node, t, op_c, current_path))
            if op_c.neq(jump, current):
                return jump
    if op_c.greater(len(current_path), 1):
        op_c.noop(current_path.pop())
        return current_path[-1]

def residual_graph_to_flow(G, s, t, op_c):
    for (u,v) in G.edges:
        G[u][v]["f"] = op_c.get_max(0, G[u][v]["weight"] - G[u][v]["res"])
    flow_sum = op_c.assign(0)
    for v in G[s]:
        flow_sum += op_c.noop(G[s][v]["f"])
    return flow_sum




#___________________________________________________________________________________


def get_topo_order(G, s, t):
    topo_order = []
    successor = {s : []}
    data_struct = {s : [0, []]}
    current_level = {s}
    while current_level:
        next_predecessor = defaultdict(lambda : [])
        next_level = set()
        for u in current_level:
            for v in G[u]:
                if G[u][v]["res"] > 0 and not v in data_struct:
                    next_level.add(v)
                    next_predecessor[v].append(u)
        if t in next_level:
            next_level = [t]
        for v in next_level:
            data_struct[v] = [0, []]
            successor[v] = []
            topo_order.append(v)
            for u in next_predecessor[v]:
                successor[u].append(v)
        if next_level == [t]:
            topo_order.pop()
            return topo_order, successor, data_struct
        current_level = next_level
    return -1, -1, -1
                
def init_preflow_push(G, s, t):
    topo_order, successor, data_struct = get_topo_order(G, s, t)
    temp_flow = defaultdict(lambda : 0)
    if topo_order == -1:
        return [], [], [], []
    for v in successor[s]:
        f_e = G[s][v]["res"]
        temp_flow[(s, v)] = f_e
        data_struct[v][0] = f_e
        data_struct[v][1].append((s, f_e))
    return topo_order, successor, data_struct, temp_flow

def get_last_active_node(topo_order, data_struct):
    for i in range(len(topo_order), 0, -1):
        u = topo_order[i-1]
        if data_struct[u][0] > 0:
            return u
    return None
        
def preflow_push_nach_KorteVygen(G, s, t):
    topo_order, successor, data_struct, temp_flow = init_preflow_push(G, s, t)
    done = set()
    if temp_flow:
        while True:
            for u in topo_order:
                if data_struct[u][0] > 0:
                    for v in successor[u]:
                        if temp_flow[(u,v)] < G[u][v]["res"] and not v in done:
                            delta = min(G[u][v]["res"] - temp_flow[(u,v)], data_struct[u][0])
                            temp_flow[(u,v)] += delta
                            data_struct[u][0] -= delta
                            data_struct[v][0] += delta
                            data_struct[v][1].append((u, delta))
                            if data_struct[u][0] == 0:
                                break
            last_active_v = get_last_active_node(topo_order, data_struct)
            if last_active_v == None:
                break
            while data_struct[last_active_v][0] > 0:
                u, old_delta = data_struct[last_active_v][1].pop()
                delta = min(old_delta, data_struct[last_active_v][0])
                temp_flow[(u, last_active_v)] -= delta
                data_struct[u][0] += delta
                data_struct[last_active_v][0] -= delta
                if data_struct[last_active_v][0] < 1e-14:
                    data_struct[last_active_v][0] = 0
                done.add(last_active_v)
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