# -*- coding: utf-8 -*-
"""
Created on Fri Aug 12 16:17:40 2022

@author: cedri
"""
import networkx as nx
import numpy as np
import matplotlib.pyplot as pt



def colored_network (G, positions = -1):
    if positions == -1:
        positions = nx.spring_layout(G)
        positions.update({"s": (-1.5, 0), "t":(1.5,0)})
    coloring = ["black" if (val == 0) else "red" for e, val in nx.get_edge_attributes(G, "f").items()]
    nx.draw_networkx_nodes(G, pos = positions)
    nx.draw_networkx_labels(G, pos = positions)
    nx.draw_networkx_edge_labels(G, pos = positions, edge_labels = {(u,v) : G[u][v]["f"] if G[u][v]["f"] > 0 else "" for (u,v) in G.edges})
    nx.draw_networkx_edges(G, pos = positions, edge_color = coloring, connectionstyle="arc3,rad=0.05")
    pt.show()
    return positions

def resid_network_detail (G, positions = -1):
    if positions == -1:
        positions = nx.spring_layout(G)
        positions.update({"s": (-1.5, 0), "t":(1.5,0)})
    coloring = ["black" if (val > 0) else "red" for e, val in nx.get_edge_attributes(G, "res").items()]
    nx.draw_networkx_nodes(G, pos = positions)
    nx.draw_networkx_labels(G, pos = positions)
    nx.draw_networkx_edge_labels(G, pos = positions, edge_labels = {(u,v) : (G[u][v]["weight"], G[u][v]["f"], G[u][v]["res"]) 
                                                                    if G[u][v]["res"] > 0 else "" for (u,v) in G.edges})
    nx.draw_networkx_edges(G, pos = positions, edge_color = coloring, connectionstyle="arc3,rad=0.05")
    pt.show()    
    return positions

def resid_network (G, positions = -1):
    if positions == -1:
        positions = nx.spring_layout(G)
        positions.update({"s": (-1.5, 0), "t":(1.5,0)})
    coloring = ["black" if (val > 0) else "red" for e, val in nx.get_edge_attributes(G, "res").items()]
    nx.draw_networkx_nodes(G, pos = positions)
    nx.draw_networkx_labels(G, pos = positions)
    nx.draw_networkx_edges(G, pos = positions, edge_color = coloring, connectionstyle="arc3,rad=0.05")
    pt.show()    
    return positions


def network (G, positions = -1):
    if positions == -1:
        positions = nx.spring_layout(G)
        positions.update({"s": (-1.5, 0), "t":(1.5,0)})
    nx.draw_networkx_nodes(G, pos = positions)
    nx.draw_networkx_labels(G, pos = positions)
    nx.draw_networkx_edges(G, pos = positions, connectionstyle="arc3,rad=0.05")
    pt.show()
    return positions
    
def bipart_network (G, positions = -1, s = "s", t = "t"):
    X1, X2 = nx.bipartite.sets(G, top_nodes = ["t", *range(1, int(len(G)/2))])
    if not "t" in X1:
        tmp = X1
        X1 = X2
        X2 = tmp
    X1.remove(t)
    X2.remove(s)
    X1, X2 = (list(X1), list(X2))
    if positions == -1:
        positions = {"s" : (0,10), "t" : (15,10)}
        positions.update({X1[i] : (5, i/len(X1) * 20) for i in range(0,len(X1))})
        positions.update({X2[i] : (10, i/len(X2) * 20) for i in range(0,len(X2))})
    coloring = ["black" if (val == 0) else "red" for e,val in nx.get_edge_attributes(G, "f").items()]
    
    nx.draw_networkx_nodes(G, pos = positions)
    nx.draw_networkx_labels(G, pos = positions)
    nx.draw_networkx_edges(G, pos = positions, edge_color = coloring, connectionstyle="arc3,rad=0.1")
    pt.show()
    return positions
    
def layered_network (G, positions = -1, keywrd = "subset"):
    coloring = ["black" if (val == 0) else "red" for e,val in nx.get_edge_attributes(G, "f").items()]
    if not "bipartite_layout" in G.graph:
        X1, X2 = nx.bipartite.sets(G, top_nodes = range(1, int(len(G)/2)))
        G.add_nodes_from(X1, subset = 1)
        G.add_nodes_from(X2, subset = 2)
        G.nodes["s"]["subset"] = 0
        G.nodes["t"]["subset"] = 3
        keywrd = "subset"
    positions = nx.multipartite_layout(G, subset_key = keywrd)
    nx.draw_networkx_nodes(G, pos = positions)
    nx.draw_networkx_labels(G, pos = positions)
    nx.draw_networkx_edges(G, pos = positions, edge_color = coloring, connectionstyle="arc3,rad=0.1")
    pt.show()
    return positions
    
def reduced_layered_network (G, keywrd = "dist"):
    positions = nx.multipartite_layout(G, subset_key = keywrd)
    nx.draw_networkx_nodes(G, pos = positions)
    nx.draw_networkx_labels(G, pos = positions)
    nx.draw_networkx_edges(G, pos = positions, edgelist = [(u,v) for (u,v) in G.edges if G.nodes[u][keywrd] + 1 == G.nodes[v][keywrd] and G[u][v]["res"] > 0])
    pt.show()
    return positions

def colored_layered_network (G, positions = -1, keywrd = "subset"):
    coloring = ["black" if (val == G[e[0]][e[1]]["weight"]) else "red" for e,val in nx.get_edge_attributes(G, "res").items()]
    nx.draw_networkx_nodes(G, pos = positions)
    nx.draw_networkx_labels(G, pos = positions)
    nx.draw_networkx_edges(G, pos = positions, edgelist = [(u,v) for (u,v) in G.edges if G.nodes[u][keywrd] + 1 == G.nodes[v][keywrd]])
    pt.show()
    return positions

def connections_from_s (G, positions = -1):
    if positions == -1:
        positions = nx.spring_layout(G)
        positions.update({"s": (-1.5, 0), "t":(1.5,0)})
    nx.draw_networkx_nodes(G, pos = positions)
    nx.draw_networkx_nodes(G, pos = positions, node_color = "red", nodelist = [n for n in G if nx.has_path(G, source="s", target=n)])
    nx.draw_networkx_labels(G, pos = positions)#, nodelist = ["s","t"])
    nx.draw_networkx_edges(G, pos = positions, connectionstyle="arc3,rad=0.05")
    pt.show()
    return positions