#!! All Data should be in the Graph-Object
import networkx as nx
import queue



def initResidGraph (G):
    for (u,v) in G.edges:
        if not "f" in G[u][v]:
            G[u][v]["f"] = 0
        if not G.has_edge(v, u):
            G.add_edge(v, u, weight = 0, f = 0, not_in_og_graph = True, res = G[u][v]["f"])
        res = G[u][v]["weight"] - G[u][v]["f"] + G[v][u]["f"]
        G[u][v]["res"] = max(0, res)
    
def augment_along_Path_simplistic (G, P, val = None):
    path = list(nx.utils.pairwise(P))
    if not val:
        val = min([G[u][v]["res"] for u, v in path])
    for u,v in path:
        G[u][v]["f"] += val
        G[v][u]["f"] = max(0, G[v][u]["f"] - val)
            
def find_path_with_res_DFS(G, s, t, current_path = None):
    if not current_path:
        current_path = []
    current_path += [s]
    if s == t:
        return current_path
    
    for neighbor in G[s]:
        if neighbor not in current_path and G[s][neighbor]["res"] > 0:
            next_path = find_path_with_res_DFS(G, neighbor, t, current_path)
            if next_path:
                return next_path
            else:
                current_path.pop()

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

def simple_Edmonds_Karp (G, s = "s", t = "t"):
    initResidGraph(G)
    P = find_path_with_res_BFS(G, s, t)
    while P:
        augment_in_res_graph (G, P)
        P = find_path_with_res_BFS(G, s, t)
    for (u,v) in G.edges:
        G[u][v]["f"] = max(0, G[u][v]["weight"] - G[u][v]["res"])
    flow_sum = 0
    for v in G[s]:
        flow_sum += G[s][v]["f"]
    return flow_sum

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
            current_path += [(current, next_node)]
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
                
def dinic_nach_cherkassky_no_backtrack(G, s = "s", t = "t"):
    initResidGraph(G)
    rank_all_dist_BFS(G, s, t)
    while G.nodes[t]["dist"] < float("inf"):
        augment_with_DFS_no_backtrack(G, s, t)
        rank_all_dist_BFS(G, s, t)
    for (u,v) in G.edges:
        G[u][v]["f"] = max(0, G[u][v]["weight"] - G[u][v]["res"])
    flow_sum = 0
    for v in G[s]:
        flow_sum += G[s][v]["f"]
    return flow_sum

def rank_all_dist_BFS_smart(G, s, t, nodes_to_reset = []):
    for n in nodes_to_reset:
        G.nodes[n]["dist"] = float("inf")
    G.nodes[s]["dist"] = 0
    Q = queue.Queue()
    Q.put(s)
    while not Q.empty():
        u = Q.get()
        for v in G[u]:
            if G.nodes[v]["dist"] == float("inf") and G[u][v]["res"] > 0:
                G.nodes[v]["dist"] = G.nodes[u]["dist"] + 1
                Q.put(v)
                if v == t:
                    return

def augment_with_DFS(G, current, t, current_path = None, nodes_to_reset = None):
    if not current_path:
        current_path = [current]
    if current == t:
        edges = list(nx.utils.pairwise(current_path))
        eps = min(G[u][v]["res"] for u,v in edges)
        nodes_to_reset.update(current_path)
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
            jump = augment_with_DFS(G, next_node, t, current_path, nodes_to_reset)
            if jump != current:
                return jump
    if len(current_path) > 1:
        current_path.pop()
        return current_path[-1]
                
def dinic_nach_cherkassky(G, s = "s", t = "t"):
    initResidGraph(G)
    rank_all_dist_BFS_smart(G, s, t, G)
    while G.nodes[t]["dist"] < float("inf"):
        nodes_to_reset = set()
        augment_with_DFS(G, s, t, nodes_to_reset = nodes_to_reset)
        rank_all_dist_BFS_smart(G, s, t, nodes_to_reset)
    for (u,v) in G.edges:
        G[u][v]["f"] = max(0, G[u][v]["weight"] - G[u][v]["res"])
    flow_sum = 0
    for v in G[s]:
        flow_sum += G[s][v]["f"]
    return flow_sum

def calc_net_flow(G, n = "s"):
    return sum(G[n][v]["f"] for v in G[n] if "f" in G[n][v]) - sum(G[v][n]["f"] for v in G if (G.has_edge(v, n) and "f" in G[v][n]))
                
def calc_cut_flow(G, nodes = ["s"]):
    return sum(calc_net_flow(G, n) for n in nodes)

def calc_cut_capacity (G, nodes = ["s"]):
    sum(G[u][v]["c"] for (u,v) in G.edges if u in nodes and not v in nodes)

def all_nodes_reachable_from (G, n = "s"):
    out = {n}
    reachable = {key for key, value in G[n].items()}
    while (not out >= reachable):
        out |= reachable
        for v in reachable - out:
            reachable |= {key for key, value in G[n].items()}
    return out

def augment_along_edge (G, G_f, u, v, gamma):
    G_uv_f, G_vu_f = (0, 0)
    try:
        G_uv_f = G[u][v]["f"]
    except Exception:
        None
    try:
        G_vu_f = G[v][u]["f"]
    except Exception:
        None
    G_uv_f = max(0, G_uv_f + gamma - G_vu_f)
    G_vu_f = max(0, G_vu_f - gamma)
    if (u,v) in G.edges:
        G[u][v]["f"] = G_uv_f
    if (v,u) in G.edges:
        G[v][u]["f"] = G_vu_f


    if G_f[u][v]["res"] == gamma:
        G_f.remove_edge(u,v)
    else:
        G_f[u][v]["res"] -= gamma
    if (v,u) in G_f.edges:
        G_f[v][u]["res"] += gamma
    else:
        G_f.add_edge(v,u, res = gamma); 

def simplest_Dinic(G):
    G_f = residGraph(G)
    while (nx.has_path(G_f, source="s", target="t")):
    #    print("__")
        level_graph = nx.DiGraph()
        current_level = {"s"}
        all_level = {"s"}
        i = 0
        level_graph.add_node("s", layer = i)
        while not "t" in current_level:
            next_level = set()
            i += 1
            for v in current_level:
                for neighbor, data in G_f[v].items():
                    if not neighbor in all_level:
                        next_level.add(neighbor)
                        level_graph.add_edge(v,neighbor, res = data["res"])
            level_graph.add_nodes_from(next_level, layer=i)
            all_level |= next_level
            current_level = next_level
        pos = nx.multipartite_layout(level_graph, subset_key="layer")
    #    nx.draw(level_graph, pos, with_labels = 1)
    #    pt.show()
        blocking_flow = {}
        while (nx.has_path(level_graph, source="s", target="t")):
            P = nx.shortest_path(level_graph, source="s", target="t")
            edges = [(P[i-1],P[i]) for i in range(1,len(P))]
            gamma = min((level_graph[u][v]["res"] for (u,v) in edges))
            for (u,v) in edges:
                level_graph[u][v]["res"] -= gamma
                if level_graph[u][v]["res"] == 0:
                    level_graph.remove_edge(u,v)
                if not (u,v) in blocking_flow:
                    blocking_flow[(u,v)] = gamma
                else:
                    blocking_flow[(u,v)] += gamma
    #        print(".")
    #    nx.draw(level_graph, pos, with_labels = 1)
    #    pt.show()
        for ((u,v), val) in blocking_flow.items():
            augment_along_edge (G, G_f, u, v, val)






