#!! All Data should be in the Graph-Object
import networkx as nx
import queue
from collections import defaultdict

######### main_algorithms #########

def very_slow_ford_fulkerson (G, s = "s", t = "t"):
    initResidGraph(G)
    path = find_path_with_res_DFS(G, s, t)
    while path:
        augment_along_Path_simplistic(G, path)
        initResidGraph(G)
        path = find_path_with_res_DFS(G, s, t)
    flow_sum = 0
    for v in G[s]:
        flow_sum += G[s][v]["f"]
    return flow_sum


def Edmonds_Karp (G, s = "s", t = "t"):
    initResidGraph(G)
    P = find_path_with_res_BFS(G, s, t)
    while P:
        augment_in_res_graph (G, P)
        P = find_path_with_res_BFS(G, s, t)
    return residual_graph_to_flow(G, s, t)
           
    
def dinic_nach_cherkassky_no_backtrack(G, s = "s", t = "t"):
    initResidGraph(G)
    rank_all_dist_BFS(G, s, t)
    while G.nodes[t]["dist"] < float("inf"):
        augment_with_DFS_no_backtrack(G, s, t)
        rank_all_dist_BFS(G, s, t)
    return residual_graph_to_flow(G, s, t)


def dinic(G, s = "s", t = "t"):
    initResidGraph(G)
    nodes_to_reset = set(G.nodes)
    rank_all_dist_BFS_smart(G, s, t, nodes_to_reset)
    while G.nodes[t]["dist"] < float("inf"):
        augment_with_DFS(G, s, t)
        rank_all_dist_BFS_smart(G, s, t, nodes_to_reset)
    return residual_graph_to_flow(G, s, t)


def dinic_nach_cherkassky_old(G, s = "s", t = "t"):
    initResidGraph(G)
    rank_all_dist_BFS(G, s, t)
    while G.nodes[t]["dist"] < float("inf"):
        augment_with_DFS(G, s, t)
        rank_all_dist_BFS(G, s, t)
    return residual_graph_to_flow(G, s, t)


def preflow_push(G, s = "s", t = "t"):
    initResidGraph(G)
    additional_flow = preflow_push_nach_KorteVygen(G, s, t)
    while additional_flow:
        for (u,v) in additional_flow:
            G[u][v]["res"] -= additional_flow[(u,v)]
            G[v][u]["res"] += additional_flow[(u,v)]
        additional_flow = preflow_push_nach_KorteVygen(G, s, t)
    return residual_graph_to_flow(G, s, t)

def find_min_cut_edges(G, s = "s"):
    current_cut_set = set()
    next_nodes = {s}
    cut_edges = defaultdict(list)

    while next_nodes:
        current_cut_set |= next_nodes
        nodes_to_check = {u for u in next_nodes}
        next_nodes = set()
        for u in nodes_to_check:
            for v in G[u]:
                if not v in current_cut_set and not v in next_nodes:
                    if G[u][v]["res"] > 0:
                        next_nodes.add(v)
                        if v in cut_edges:
                            del cut_edges[v]
                    else:
                        cut_edges[v].append(u)
    output = set()
    for v in cut_edges:
        output |= {(u,v) for u in cut_edges[v]}
    return output

def find_min_cut_nodes(G, s = "s"):
    current_cut_set = set()
    next_nodes = {s}
    cut_edges = defaultdict(list)

    while next_nodes:
        current_cut_set |= next_nodes
        nodes_to_check = {u for u in next_nodes}
        next_nodes = set()
        for u in nodes_to_check:
            for v in G[u]:
                if not v in current_cut_set and not v in next_nodes:
                    if G[u][v]["res"] > 0:
                        next_nodes.add(v)
    return current_cut_set

def find_min_cut_tuple(G, s = "s"):
    current_cut_nodes = set()
    next_nodes = {s}
    cut_edges = defaultdict(list)

    while next_nodes:
        current_cut_nodes |= next_nodes
        nodes_to_check = {u for u in next_nodes}
        next_nodes = set()
        for u in nodes_to_check:
            for v in G[u]:
                if not v in current_cut_nodes and not v in next_nodes:
                    if G[u][v]["res"] > 0:
                        next_nodes.add(v)
                        if v in cut_edges:
                            del cut_edges[v]
                    else:
                        cut_edges[v].append(u)
    min_cut_edges = set()
    for v in cut_edges:
        min_cut_edges |= {(u,v) for u in cut_edges[v]}
    return current_cut_nodes, min_cut_edges





######### Auxiliary methods #########

def initResidGraph (G):
    for (u,v) in G.edges:
        if not "f" in G[u][v]:
            G[u][v]["f"] = 0
        if not G.has_edge(v, u):
            G.add_edge(v, u, weight = 0, f = 0, not_in_og_graph = True, res = G[u][v]["f"])
        elif not "f" in G[v][u]:
            G[v][u]["f"] = 0
            G[v][u]["res"] = G[u][v]["f"]
        res = G[u][v]["weight"] - G[u][v]["f"] + G[v][u]["f"]
        G[u][v]["res"] = max(0, res)
    
def augment_along_Path_simplistic (G, P, val = None):
    path = list(nx.utils.pairwise(P))
    if not val:
        val = min([G[u][v]["res"] for u, v in path])
    for u,v in path:
        G[u][v]["f"] += max(0, val - G[v][u]["f"])
        G[v][u]["f"] = max(0, G[v][u]["f"] - val)
            
def find_path_with_res_DFS(G, s, t, current_path = None, visited = None):
    if not current_path:
        current_path = []
    if not visited:  #############
        visited = set() ##########
    current_path.append(s)##########
    visited.add(s) ######
    if s == t:
        return current_path
    
    for neighbor in G[s]:
        if neighbor not in visited and G[s][neighbor]["res"] > 0:#########
            next_path = find_path_with_res_DFS(G, neighbor, t, current_path, visited)
            if next_path:
                return next_path
            else:
                current_path.pop()

def find_path_with_res_BFS(G, s, t):
    Q = queue.Queue()
    Q.put(s)
    pred = {s : None}
    while not Q.empty():
        u = Q.get()
        for v in G[u]:
            if not v in pred and G[u][v]["res"] > 0:
                pred[v] = u
                Q.put(v)
                if v == t:
                    Q = queue.Queue()
    if t in pred:
        current = t
        path = []
        while current != None:
            path.append(current)
            current = pred[current]
        path.reverse()
        return path
    
def augment_in_res_graph (G, P):
    path = list(nx.utils.pairwise(P))
    val = min([G[u][v]["res"] for u, v in path])
    for (u,v) in path:
        G[u][v]["res"] = max(0, G[u][v]["res"] - val)
        G[v][u]["res"] += val

def rank_all_dist_BFS(G, s, t):
    visited = {s}
    for v in G:
        G.nodes[v]["dist"] = float("inf")
    G.nodes[s]["dist"] = 0
    Q = queue.Queue()
    Q.put(s)
    while not Q.empty():
        u = Q.get()
        current_dist = G.nodes[u]["dist"]
        for v in G[u]:
            if not v in visited and G[u][v]["res"] > 0:
                G.nodes[v]["dist"] = current_dist + 1
                visited.add(v)
                Q.put(v)
                if v == t:
                    return

def augment_with_DFS_no_backtrack(G, current, t, current_path = None):
    if not current_path:
        current_path = []
    for next_node in G[current]:
        if G.nodes[next_node]["dist"] ==  G.nodes[current]["dist"] + 1 and G[current][next_node]["res"] > 0:
            current_path.append((current, next_node))
            if next_node == t:
                eps = min(G[u][v]["res"] for u,v in current_path)
                for (u,v) in current_path:
                    G[u][v]["res"] -= eps
                    G[v][u]["res"] += eps
                if current_path:
                    current_path.pop()
            else:
                augment_with_DFS_no_backtrack(G, next_node, t, current_path)
                if current_path:
                    current_path.pop()

                    
def rank_all_dist_BFS_smart(G, s, t, nodes_to_reset = []):
    for n in nodes_to_reset:
        G.nodes[n]["dist"] = float("inf")
    G.nodes[s]["dist"] = 0
    nodes_to_reset = set()
    Q = queue.Queue()
    Q.put(s)
    while not Q.empty():
        u = Q.get()
        for v in G[u]:
            if G.nodes[v]["dist"] == float("inf") and G[u][v]["res"] > 0:
                G.nodes[v]["dist"] = G.nodes[u]["dist"] + 1
                Q.put(v)
                nodes_to_reset.add(v)
                if v == t:
                    return

def augment_with_DFS(G, current, t, current_path = None):
    if not current_path:
        current_path = [current]
    if current == t:
        edges = list(nx.utils.pairwise(current_path))
        eps = min(G[u][v]["res"] for u,v in edges)
        backtracked = False
        for (u,v) in edges:
            G[u][v]["res"] -= eps
            G[v][u]["res"] += eps
            if not backtracked and G[u][v]["res"] == 0:
                current = u
                while current_path.pop() != v:
                    backtracked = True
        return current
    for next_node in G[current]:
        if G.nodes[next_node]["dist"] ==  G.nodes[current]["dist"] + 1 and G[current][next_node]["res"] > 0:
            current_path.append(next_node)
            jump = augment_with_DFS(G, next_node, t, current_path)
            if jump != current:
                return jump
    if len(current_path) > 1:
        current_path.pop()
        return current_path[-1]

    
    
def residual_graph_to_flow(G, s, t):
    for (u,v) in G.edges:
        G[u][v]["f"] = max(0, G[u][v]["weight"] - G[u][v]["res"])
    flow_sum = 0
    for v in G[s]:
        flow_sum += G[s][v]["f"]
    return flow_sum
    
def calc_flow(G, s, t):
    flow_sum = 0
    for v in G[s]:
        flow_sum += G[s][v]["f"] -  G[v][s]["f"]
    return flow_sum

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
            if not entry in {"subset", "is_gate", "node_type"}:
                del G.nodes[n][entry]