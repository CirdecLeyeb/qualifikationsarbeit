# -*- coding: utf-8 -*-
"""
Created on Tue Feb  7 09:56:04 2023

@author: cedri
"""

import networkx as nx
import numpy as np
import random as rd
import queue
from collections import defaultdict
import time
import matplotlib

import time
import cv2
import os

import graph_generation as op
import graph_visualisation as show
import sensible_implementation as impl
import counting_implementation as count
import checking_and_calculating as check
import execute_comparison as comp
from IPython.display import clear_output


def processing_fbb_comparison(alg_names, 
               node_count = [100, 125, 150], 
               num_of_tries = 10,
               specifics = None):
    graph_type = "graph_from_circuit"
    data = {"alg_names":alg_names, "node_count":node_count, "graph_type":graph_type,
            "num_of_tries":num_of_tries, "specific_graphs":specifics}
    if not os.path.exists("data\\results\\%s"%graph_type):
        os.makedirs("data\\results\\%s"%graph_type)
    for out in comp.yield_comparison_fbb(alg_names, node_count, num_of_tries, specifics):
        if out[0]:
            alg_name, V, E, operations_count = out[1:]
            for keyw in operations_count:
                print(f"{V}, {E}, {operations_count[keyw]}, {time.time()}, True\n")
        else:
            if out[1] == "restart bc overshot":
                print(f"{time.strftime('%X')} - Restarted because Bipartition got out of hand")
                time.sleep(5)
            elif out[1] == "Error occured":
                print(f"{time.strftime('%X')} - Restarted because an error occured")
                time.sleep(5)
            comp.update_progress(data, out[1], clear_method = clear_output, **out[2])
            
            
folder = "data\\circuits\\"
all_circuits = [s for s in os.listdir(folder) if s.endswith(".bench")]
lower, upper = 1600, 5000
not_all_circuits = [s for s in all_circuits if lower < int(s.split(".")[0][1:]) and int(s.split(".")[0][1:]) < upper]
rd.shuffle(not_all_circuits)
processing_fbb_comparison(alg_names = ["Edmonds_Karp", "dinic"],#, "preflow_push"], 
               node_count = None,
               num_of_tries = 1,
               specifics = not_all_circuits)