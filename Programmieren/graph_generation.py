import networkx as nx
import numpy as np
import random as rd
import csv
import os
import matplotlib
import matplotlib.pyplot as pt
from matplotlib.patches import Rectangle
from collections import defaultdict
import matplotlib.image as img

def rand_weight_graph(n, p = 0.1, lowest_value = 0, highest_value = 5):
    rand_graph = nx.gnp_random_graph(n, p, directed=True)
    for (u,v) in rand_graph.edges:
        rand_graph[u][v]["f"] = 0
        rand_graph[u][v]["weight"] = np.random.uniform(lowest_value, highest_value)
    return rand_graph

def rand_network(n, p = 0.1, lowest_value = 0, highest_value = 5):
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
    
def rand_bipart_dir_network(n, p = 0.1, backwards_p = 0.3):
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
    G.graph["bipartite_layout"] = True
    G.graph["fixed_start"] = ("s", "t")
    return G
        
def real_rand_bipart_dir_network(n, p = 0.1, num_first_set = None):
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

###############################################################################################################
###############################################################################################################
###############################################################################################################

def worst_case_graph(num_nodes):
    num_edges = int(num_nodes**1.5)
    l = int(num_nodes/120)
    m = int(num_nodes/8)
    n = int(2*num_edges/num_nodes)
    return worst_case_graph_help(l,m,n)

def worst_case_graph_help(l,m,n):
    K = (l+1)*m*n
    G = nx.DiGraph()
    def make_h_einheit(i, extra_str, start, end):
        nx.add_path(G, [start, *[f"{extra_str}{i}-long-{index}" for index in range(11)], end], weight=K)
        nx.add_path(G, [start, *[f"{extra_str}{i}-short-{index}" for index in range(2)], end], weight=i*m*n)

    l_oben = ["s", *[f"v_l_oben{index}" for index in range(1,l)], "p"]
    l_unten = ["s", *[f"v_l_unten{index}" for index in range(1,l)], "q'"]
    r_oben = ["t", *[f"v_t_oben{index}" for index in range(1,l)], "p'"]
    r_unten = ["t", *[f"v_t_unten{index}" for index in range(1,l)], "q"]
    for i in range(1,l+1):
        make_h_einheit(i, "l_oben", l_oben[i-1], l_oben[i])
        make_h_einheit(i, "l_unten", l_unten[i-1], l_unten[i])
        make_h_einheit(i, "r_oben", r_oben[i], r_oben[i-1])
        make_h_einheit(i, "r_unten", r_unten[i], r_unten[i-1])

    for index in range(m):
        G.add_edge("p", f"S_1-{index}", weight = K)
        G.add_edge(f"S_2-{index}", "q", weight = K)

    middle_element = nx.bipartite.havel_hakimi_graph([n]*m, [n]*m, create_using=nx.Graph())
    for u, v in middle_element.edges:
        G.add_edge(f"S_1-{u}", f"S_2-{v-m}", weight = 1)

    nx.add_path(G, ["p", *[f"side_p-{index}" for index in range(3)], "p'"], weight=K)
    nx.add_path(G, ["q'", *[f"side_q-{index}" for index in range(3)], "q"], weight=K)
    G.graph["fixed_start"] = ("s", "t")
    return G

###############################################################################################################
###############################################################################################################
###############################################################################################################
    
def get_modules(n, vo_uebung_ratio = 0.7, rt_teiln_mean_dev = (1.5, 0.2), prob_sonderwunsch = 0.2):
    with open('data/all_VOs.csv', 'r',encoding="utf8") as file:
        r = file.readlines()
        chosen_modules = rd.sample(r, int(n/(1+vo_uebung_ratio)))
    out = []
    for line in chosen_modules:
        name, sws, teilnehmerzahl = line.split(";")
        vorl_termine_pro_woche = 1 + int(int(sws)/1.9)
        teilnehmerzahl = min(1045,int(teilnehmerzahl))
        if teilnehmerzahl == -1:
            teilnehmerzahl = min(1045,int(np.emath.power(np.random.normal(*rt_teiln_mean_dev),9)))
        sonderwunsch = int(rd.random() + prob_sonderwunsch)
        out.append((name, vorl_termine_pro_woche, int(0.9*teilnehmerzahl), sonderwunsch))
        if rd.random() < vo_uebung_ratio:
            out.append((name + "_uebung", 1, int(0.9*teilnehmerzahl), sonderwunsch))
    return out

def get_all_time_slots(weekdays = 5, distribution = 3):
    all_week = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    if type(weekdays) is int:
        weekdays = all_week[:weekdays]
    all_time_slots = ["8:30", "10:30", "12:30", "14:30", "16:30", "18:30", "20:30"]
    if type(distribution) is int:
        time_slots = all_time_slots[:distribution]
        weekday_to_slots = {weekday : [weekday + "_" + t for t in time_slots] for weekday in weekdays}
    elif type(distribution) is dict:
        weekday_to_slots = {weekday : [weekday + "_" + t for t in distribution[weekday]] for weekday in distribution}
    all_slots_accumulated = [] 
    for weekday in weekday_to_slots:
        all_slots_accumulated += weekday_to_slots[weekday]
    return weekday_to_slots, all_slots_accumulated

def get_locations(n):
    with open('data/hoersaele.csv', 'r') as read_obj:
        csv_reader = csv.reader(read_obj)
        all_rooms = list(csv_reader)
    while len(all_rooms) < n:
        all_rooms = all_rooms + [[s+"__", b, c] for s,b,c in all_rooms]
    all_rooms = rd.sample(all_rooms, n)
    if ['Großer Hörsaal AM','1045','1'] not in all_rooms:
        all_rooms.pop()
        all_rooms.append(['Großer Hörsaal AM','1045','1'])    
    return all_rooms
    
    
def complicated_scheduling_network (n = None, num_module = 30, week_time_slots = [5, 3], num_locations = 4):
    if n:
        num_module = int(n/6.5)
        week_time_slots = [5, int(np.emath.log2(num_module/4))]
        num_locations = int(3*num_module/(5*np.emath.log2(num_module/4)))
    modules = get_modules(num_module)
    weekday_to_slots, all_slots_accumulated = get_all_time_slots(*week_time_slots)
    locations = get_locations(num_locations)
       
    G = nx.DiGraph()    
    G.add_nodes_from([x[0] for x in modules], subset = 1)
    G.add_nodes_from([(x[0],y) for x in modules for y in weekday_to_slots if x[1] > 1], subset = 2)
    G.add_nodes_from([(room[0], slot) for room in locations for slot in all_slots_accumulated], subset = 3)
    
    for u in modules:
        G.add_edge("s", u[0], weight = u[1], f = 0)
        for weekday in rd.sample(sorted(weekday_to_slots), k=len(weekday_to_slots)):
            if u[1] > 1:
                G.add_edge(u[0], (u[0], weekday), weight = 1, f = 0)
        for room in rd.sample(locations, k=len(locations)):
            if u[2] <= int(room[1]) and u[3] <= int(room[2]):
                for weekday in rd.sample(sorted(weekday_to_slots), k=len(weekday_to_slots)):
                    for slot in rd.sample(weekday_to_slots[weekday], k=len(weekday_to_slots[weekday])):
                        if u[1] > 1:
                            G.add_edge((u[0], weekday), (room[0], slot), weight = 1, f = 0)
                        else:
                            G.add_edge(u[0], (room[0], slot), weight = 1, f = 0)
    for room in locations:
        for slot in all_slots_accumulated:
            G.add_edge((room[0], slot), "t", weight = 1, f = 0)
    G.nodes["s"]["subset"] = 0
    G.nodes["t"]["subset"] = 4
    G.graph["bipartite_layout"] = True
    G.graph["fixed_start"] = ("s", "t")
    return G
###############################################################################################################
###############################################################################################################
################################################################################################################
def get_all_images_size():
    with open("data\\air_object_img\\size_overview.txt", "r") as file:
        return eval(file.read())

def get_random_image(image_type = "", n = None, eps = 0.2):
    d = get_all_images_size()
    relevant_images = np.asarray([s for s in d if image_type in s])
    if not n:
        return np.random.choice(relevant_images)
    all_sizes = np.vectorize(lambda file_name : d[file_name])(relevant_images)
    rel_diff = np.abs(n - all_sizes)/n
    while np.all(rel_diff > eps):
        eps += 0.2
    relevant_images = relevant_images[np.where(rel_diff <= eps)]
    rel_diff = rel_diff[np.where(rel_diff <= eps)]
    prob = 1/np.emath.power(np.where(0.05 <= rel_diff, rel_diff, 0.05), 2)
    prob = prob / np.sum(prob)
    return np.random.choice(relevant_images, p = prob)

def get_two_coords_in_image(img, data):
    import matplotlib
    matplotlib.use('TkAgg')
    f,a = pt.subplots()
    pt.imshow(img)
    nice_rectangle = [None]
    def on_move(event, data, nice_rectangle):
        if len(data) == 2 and event.inaxes:
            if nice_rectangle[0]:
                rect = two_coords_to_rect(*data, event.xdata, event.ydata)
                nice_rectangle[0].remove()
                nice_rectangle.pop()
                nice_rectangle.append(Rectangle(rect[:2], rect[2], rect[3], fill = False, color = "g"))
                a.add_patch(nice_rectangle[0])
                pt.show()
            else:
                rect = two_coords_to_rect(*data, event.xdata, event.ydata)
                nice_rectangle.pop()
                nice_rectangle.append(Rectangle(rect[:2], rect[2], rect[3], fill = False, color = "g"))
                a.add_patch(nice_rectangle[0])
                pt.show()
    def onclick(event, data):
        if not event.inaxes:
            return
        newx, newy = event.xdata, event.ydata
        if len(data) <= 1:
            data.clear()
            data.append(newx)
            data.append(newy)
        else:
            newData = two_coords_to_rect(*data, newx, newy)
            data.clear()
            for c in newData:
                data.append(c)
            pt.close()
    pt.connect('motion_notify_event', lambda a : on_move(a, data, nice_rectangle))
    pt.connect('button_press_event', lambda a : onclick(a, data))
    pt.show()
    
def two_coords_to_rect(x1,y1,x2,y2):
    if x2 < x1:
        s = x1
        x1 = x2
        x2 = s
    if y2 < y1:
        s = y1
        y1 = y2
        y2 = s
    return x1, y1, x2-x1, y2-y1
    
def convert_BGR2RGB(image):
    return image[:,:,[2, 1, 0]]
    
def get_coords_tuple_in_image(image):
    d = []
    get_two_coords_in_image(convert_BGR2RGB(image), d)
    while len(d) < 4:
        True
    return tuple(int(i) for i in d)

def get_automatic_rect_image(file_name):
    txt_file = file_name[:-4] + ".txt"
    with open(txt_file, "r") as file:
        text = file.read()
        rect = float(text[:6]), float(text[7:13]), float(text[14:20])-float(text[:6]), float(text[21:])-float(text[7:13])
        rect = tuple([int(f) for f in rect])
    return rect
    
def pick_pixel_in_image_help(img, data):    
    import matplotlib
    matplotlib.use('TkAgg')
    f,a = pt.subplots()
    pt.imshow(img)
    moving_rectangle = [False]
    def onrelease(event, data):
        moving_rectangle[0] = False
    def onclick(event, data):
        if event.inaxes:
            moving_rectangle[0] = True
            x, y = int(event.xdata), int(event.ydata)
            rect = pt.Rectangle((x - 1.5, y - 1.5), 2, 2, color=(1,0,0))
            a.add_patch(rect)
            pt.show()
            data[0].update([(a,b) for a in range(y - 1, y + 1) for b in range(x - 1, x + 1)])
        else:
            pt.close()
            data[1] = False
    def on_move(event, moving_rectangle):
        if event.inaxes:
            x, y = int(event.xdata), int(event.ydata)
            if moving_rectangle[0]:
                rect = pt.Rectangle((x - 1.5, y - 1.5), 2, 2, color=(1,0,0))
                a.add_patch(rect)
                data[0].update([(a,b) for a in range(y - 1, y + 1) for b in range(x - 1, x + 1)])
            if len(moving_rectangle) > 1:
                moving_rectangle[1].remove()
                moving_rectangle.pop()
            moving_rectangle.append(Rectangle((x-1.5,y-1.5), 2, 2, color=(0,1,0)))
            a.add_patch(moving_rectangle[1])
            pt.show()
    pt.connect('motion_notify_event', lambda a : on_move(a, moving_rectangle))
    pt.connect('button_press_event', lambda a : onclick(a, data))
    pt.connect('button_release_event', lambda a : onrelease(a, data))
    pt.show()
    
def pick_pixel_in_image(image):
    data = [set(), True]
    pick_pixel_in_image_help(convert_BGR2RGB(image), data)
    while data[1]:
        True
    return data[0]
    
def get_histogram_from_marking(marked, image, color, num_bins):    
    plain_color = np.full(image.shape, fill_value = color)
    mask = np.all(marked == plain_color, axis = 2)
    luminosity = np.sum(image[mask] * np.asarray((0.11, 0.59, 0.3)), axis = 1) / 255
    hist, bin_edges = np.histogram(luminosity, bins = num_bins, range = (0,1), density = True)
    hist = hist/num_bins
    out = {}
    for i in range(num_bins):
        out[i] = hist[i]
    return out

def get_histogram_from_outside_rect(image, rect, num_bins):
    relevant_pixel = np.concatenate(
            (image[:, :rect[1]].reshape(-1,3),
             image[:rect[0], rect[1]:].reshape(-1,3),
             image[rect[0]:, rect[1]+rect[3]:].reshape(-1,3),
             image[rect[0]+rect[2]:, rect[1]:rect[1]+rect[3]].reshape(-1,3)))
    luminosity = np.sum(relevant_pixel * np.asarray((0.11, 0.59, 0.3)), axis = 1) / 255
    hist, bin_edges = np.histogram(luminosity, bins = num_bins, range = (0,1), density = True)
    hist = hist/num_bins
    out = {}
    for i in range(num_bins):
        out[i] = hist[i]
    return out

def get_histogram_from_inside_pixels(image, inside_pixel, num_bins):
    relevant_pixel = np.asarray([image[coord] for coord in inside_pixel])
    luminosity = np.sum(relevant_pixel * np.asarray((0.11, 0.59, 0.3)), axis = 1) / 255
    hist, bin_edges = np.histogram(luminosity, bins = num_bins, range = (0,1), density = True)
    hist = hist/num_bins
    out = {}
    for i in range(num_bins):
        out[i] = hist[i]
    return out
    
def get_saved_hist(img_file_name, num_bins):
    img_type, number = img_file_name.split("\\")[-1].split("_")
    folder = img_file_name[:-len(img_file_name.split("\\")[-1])]
    number = int(number[:-4])
    csv_same_type = [s for s in os.listdir(folder) if s.endswith(".csv") and s.startswith(img_type)]
    difference = np.abs([int(s.split("_")[-1][:-4]) - number for s in csv_same_type])
    nearest_hist = folder + csv_same_type[np.argmin(difference)]
    with open(nearest_hist, "r") as file:
        hist = file.read().split(";")
    out = {}
    for i in range(num_bins):
        out[i] = float(hist[i])
    return out
    
def bgr_to_luminosity(arr):
    out = np.sum(arr*np.asarray((0.11, 0.59, 0.3)) / 255)
    if out >= 1:
        print("Aha!")
        out = 0.99
    return out

def weighted_neighbors(radius): 
## only neighbors to the bottom or left as in:
#  No  No  No 
#  No   X  Yes
#  Yes Yes Yes
    r = int(radius + 1)
    array = np.zeros((r,2*r))
    center = [-1,r-1]
    a = np.indices(array.shape).reshape(2,-1).T
    a = np.concatenate((a-np.array(center), np.linalg.norm(a-np.array(center), axis = 1).reshape(-1,1)), axis=1)
    a = a[np.all(a <= radius, axis = 1)]
    lefties = np.arange(1,int(radius+1)).reshape(-1,1)
    rest = np.concatenate([np.zeros(lefties.shape), lefties, lefties], axis = 1)
    a = np.concatenate([a, rest])
    return a

def calc_edge_capacity(pixel1, pixel2, dist, beta, gamma):
    return float(gamma * np.exp(-np.linalg.norm((pixel1/255-pixel2/255)) * beta) / dist)
    
def graph_from_image(n = None, file_name = None, image = None, marking = "full_autmatic"):
    if not file_name:
        file_name = get_random_image(image_type = "DRONE", n = n)
    if not image:
        image = 255*img.imread(file_name)
    
    num_bins = 30
    neighborhood = 1.5
    min_val_hist = 0.01
    gamma = 15
    beta = 20
    K = 40
        
    if type(marking) is str:
        if marking == "half_autmatic":
            rect = get_automatic_rect_image(file_name)
            bgd_hist = get_histogram_from_outside_rect(image, rect, num_bins)
            inside_pixel = pick_pixel_in_image(image)
            fgd_hist = get_histogram_from_inside_pixels(image, inside_pixel, num_bins)
        elif marking == "full_autmatic":
            rect = get_automatic_rect_image(file_name)
            bgd_hist = get_histogram_from_outside_rect(image, rect, num_bins)
            inside_pixel = []
            fgd_hist = get_saved_hist(file_name, num_bins)
        elif marking == "manual":
            rect = get_coords_tuple_in_image(image)
            bgd_hist = get_histogram_from_outside_rect(image, rect, num_bins)
            inside_pixel = pick_pixel_in_image(image)
            fgd_hist = get_histogram_from_inside_pixels(image, inside_pixel, num_bins)
    else:
        BGD_color, FGD_color = np.asarray([255,0,0], dtype="uint8"), np.asarray([0,0,255], dtype="uint8")
        bgd_hist = get_histogram_from_marking(marking, image, BGD_color, num_bins)
        fgd_hist = get_histogram_from_marking(marking, image, FGD_color, num_bins)
        inside_pixel = []

    G = nx.DiGraph()
    G.add_node("FGD")
    G.add_node("BGD")
    G.graph["fixed_start"] = ("FGD", "BGD")
    G.graph["rect"] = rect
    G.graph["file_name"] = file_name
    height, width = len(image), len(image[0])
    neighbors = weighted_neighbors(neighborhood)

    for j in range(rect[0], rect[0] + rect[2] + 1):
        for i in range(rect[1], rect[1]+rect[3] + 1):
            if j == rect[0] or j == rect[0]+rect[2] or i == rect[1] or i == rect[1]+rect[3]:
                G.add_edge(str((i,j)), "BGD", weight=K, p = 1)
            elif (i,j) in inside_pixel:
                G.add_edge("FGD", str((i,j)), weight=K, p = 1)
            else:
                lum = bgr_to_luminosity(image[i,j])
                G.add_edge(str((i,j)), "BGD", weight=-np.log(max(fgd_hist[int(lum*num_bins)], min_val_hist)), p = max(bgd_hist[int(lum*num_bins)], min_val_hist)) ## ggf. minimal-Wert hinzufügen
                G.add_edge("FGD", str((i,j)), weight=-np.log(max(bgd_hist[int(lum*num_bins)], min_val_hist)), p = max(fgd_hist[int(lum*num_bins)], min_val_hist))
            for idiff, jdiff, dist in neighbors:
                if i + idiff < rect[1]+rect[3] + 1 and j + jdiff >= rect[0] and j + jdiff < rect[0] + rect[2] + 1:
                    otherpixel = (int(i+idiff), int(j+jdiff))
                    weight = calc_edge_capacity(image[i,j], image[otherpixel], dist, beta, gamma)
                    G.add_edge(str((i,j)), str(otherpixel), weight=weight)
                    G.add_edge(str(otherpixel), str((i,j)), weight=weight)
    return G
###############################################################################################################
###############################################################################################################
###############################################################################################################

def get_random_circuit(n = None, eps = 0.2, specific = None):
    folder = "data\\circuits\\"
    all_circuits = [s for s in os.listdir(folder) if s.endswith(".bench")]
    if specific:
        if len(specific) > 20:
            with open(specific, "r") as file:
                return file.read().split("\n"), specific
        with open(folder + specific, "r") as file:
            return file.read().split("\n"), folder + specific
    with open("data\\circuits\\size_overview.txt", "r") as file:
        d = eval(file.read())
    circuits = np.asarray(all_circuits)
    file_name = np.random.choice(circuits)
    if n:
        all_sizes = np.vectorize(lambda file_name : d[file_name])(circuits)
        rel_diff = np.abs(n - all_sizes)/n
        while np.all(rel_diff > eps):
            eps += 0.2
        circuits = circuits[np.where(rel_diff <= eps)]
        rel_diff = rel_diff[np.where(rel_diff <= eps)]
        prob = 1/np.emath.power(np.where(0.05 <= rel_diff, rel_diff, 0.05), 2)
        prob = prob / np.sum(prob)   
        file_name = np.random.choice(circuits, p = prob)
    with open(folder + file_name, "r") as file:
        return file.read().split("\n"), folder + file_name
    
def graph_from_circuit(n = None, specific = None):
    lines, file_name = get_random_circuit(n = n, specific = specific)
    G = nx.DiGraph()
    ops_count = defaultdict(lambda : int())
    inputs = set()
    outputs = set()
    K = len(lines)
    for line in lines:
        if not line.startswith("#") and len(line) > 0:
            if line.startswith("INPUT"):
                node = line.split("(")[-1][:-1].replace(" ", "")
                inputs.add(node)
                G.add_edge(node + "_n1", node + "_n2", weight = 1)
                G.add_edge("INPUT", node + "_n1", weight = K, op_type = "in")
                G.add_edge(node + "_n2", "INPUT", weight = K, op_type = "in")
            elif line.startswith("OUTPUT"):
                node = line.split("(")[-1][:-1].replace(" ", "")
                outputs.add(node)
            else:
                out_node = line.split(" ")[0]
                op = line.split(" ")[2].split("(")[0]
                ops_count[op] += 1
                in_outputs = [*line.split("(")[-1][:-1].split(", "), out_node]
                component = f"{op}{len(in_outputs)-1}_{ops_count[op]}".replace(" ", "")
                G.add_node(component, is_gate = True, node_type = "gate")
                for node in in_outputs:
                    node = node.replace(" ", "")
                    if not(node in inputs or node in outputs):
                        G.add_node(node + "_n1", node_type = "net")
                    if not node in outputs:
                        G.add_edge(node + "_n1", node + "_n2", weight = 1)
                        G.add_edge(component, node + "_n1", weight = K, op_type = op)
                        G.add_edge(node + "_n2", component, weight = K, op_type = op)
    G.graph["fixed_start"] = rd.sample([n for n in G if "is_gate" in G.nodes[n]], k = 2)
    G.graph["file_name"] = file_name
    return G