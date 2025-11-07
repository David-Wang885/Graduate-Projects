"""
Assignment #2 Template file
"""
import random
import math
import numpy as np

"""
Problem Statement
--------------------
Implement the planning algorithm called Rapidly-Exploring Random Trees* (RRT)
for the problem setup given by the RRT_DUBINS_PROMLEM class.

INSTRUCTIONS
--------------------
1. The only file to be submitted is this file rrt_star_planner.py. Your
   implementation can be tested by running RRT_DUBINS_PROBLEM.PY (check the 
   main function).
2. Read all class and function documentation in RRT_DUBINS_PROBLEM carefully.
   There are plenty of helper function in the class to ease implementation.
3. Your solution must meet all the conditions specificed below.
4. Below are some do's and don'ts for this problem as well.

Conditions
-------------------
There are some conditions to be satisfied for an acceptable solution.
These may or may not be verified by the marking script.

1. The solution loop must not run for more that a certain number of random iterations
   (Specified by a class member called MAX_ITER). This is mainly a safety
   measure to avoid time-out-related issues and will be set generously.
2. The planning function must return a list of nodes that represent a collision-free path
   from start node to the goal node. The path states (path_x, path_y, path_yaw)
   specified by each node must define a Dubins-style path and traverse from node i-1 -> node i.
   (READ the documentation for the node class to understand the terminology)
3. The returned path should have the start node at index 0 and goal node at index -1,
   while the parent node for node i from the list should be node i-1 from the list, ie,
   the path should be a valid list of nodes.
   (READ the documentation of the node to understand the terminology)
4. The node locations must not lie outside the map boundaries specified by
   RRT_DUBINS_PROBLEM.map_area.

DO(s) and DONT(s)
-------------------
1. Do not rename the file rrt_star_planner.py for submission.
2. Do not change change the PLANNING function signature.
3. Do not import anything other than what is already imported in this file.
4. You can write more function in this file in order to reduce code repitition
   but these function can only be used inside the PLANNING function.
   (since only the planning function will be imported)
"""

def rrt_star_planner(rrt_dubins, display_map=False):
    """
        Execute RRT* planning using Dubins-style paths. Make sure to populate the node_list.

        Inputs
        -------------
        rrt_dubins  - (RRT_DUBINS_PROBLEM) Class conatining the planning
                      problem specification
        display_map - (boolean) flag for animation on or off (OPTIONAL)

        Outputs
        --------------
        (list of nodes) This must be a valid list of connected nodes that form
                        a path from start to goal node

        NOTE: In order for rrt_dubins.draw_graph function to work properly, it is important
        to populate rrt_dubins.nodes_list with all valid RRT nodes.
    """
    # LOOP for max iterations
    i = 0
    # Initialize node list 
    rrt_dubins.node_list = [rrt_dubins.start]

    smallx = rrt_dubins.x_lim[0]
    largex = rrt_dubins.x_lim[1]
    smally = rrt_dubins.y_lim[0]
    largey = rrt_dubins.y_lim[1]

    while i < rrt_dubins.max_iter:
        i += 1

        # Generate a random vehicle state (x, y, yaw)
        if (np.random.rand(1)[0]>0.9):
            new_node = rrt_dubins.goal # use goal as new node with a probability of 0.1
        else:
            # Random x, y with 1 decimal place
            random_x = np.around((largex - smallx) * np.random.rand(1) + smallx,1)
            random_y = np.around((largey - smally) * np.random.rand(1) + smally,1)  
            random_yaw = np.deg2rad(np.around(360*np.random.rand(1), 1))  # between (0, 360)
            rand_state = np.concatenate([random_x, random_y, random_yaw])
            new_node = rrt_dubins.Node(rand_state[0], rand_state[1], rand_state[2])



        # Find neighborhood around new_node
        neighbor_list = find_neighbors(rrt_dubins, new_node)     
        # If neighborhood exists, find cheapest neighbor
        if neighbor_list:
            cheapest_neighbor = find_cheapest_neighbor(new_node, neighbor_list, rrt_dubins)
        else:
            cheapest_neighbor = None

        # If cheapest neighbor exists, propogate and add new_node
        if cheapest_neighbor:
            new_node = rrt_dubins.propogate(cheapest_neighbor, new_node)
            rrt_dubins.node_list.append(new_node)
        else: # If no cheapest neighbor exists, find an existing node nearest to the random vehicle state
            nearest_node = find_nearest_node(new_node, rrt_dubins.node_list)
            if not nearest_node:
               continue
            new_node = rrt_dubins.propogate(nearest_node, new_node)
            if not new_node:
               continue
            # Check if path to nearest node has collisions
            if rrt_dubins.check_collision(new_node):
               rrt_dubins.node_list.append(new_node)
            else:
               continue

        # Check neighbors in neighbor list:
        if neighbor_list and cheapest_neighbor:
            for node in neighbor_list:
                if node.is_state_identical(cheapest_neighbor):
                    continue
                # Rewire for lower cost
                node = rewire_node(node, new_node, rrt_dubins)

        # Draw current view of the map
        # PRESS ESCAPE TO EXIT
        if display_map:
            rrt_dubins.draw_graph()

        # Check if new_node is close to goal
        if new_node.is_state_identical(rrt_dubins.goal):
            print("Iters:", i, ", number of nodes:", len(rrt_dubins.node_list))
            # Return path, which is a list of nodes leading to the goal
            path_node_list = traverse_nodes(new_node)
            return path_node_list

    if i == rrt_dubins.max_iter:
        print('reached max iterations')

    # Return path, but cannot find a path with max iterations reached
    return None


def find_nearest_node(new_node, node_list):
    """
        Search through all nodes and find nearest node

        Inputs
        -------------
        new_node - (Node) The node for which the nearest node is being searched.
        node_list - (list of Node) The list of all nodes to search through.

        Outputs
        --------------
        nearest_node - (Node) The nearest node found in the node list.
    """
    shortDis = float('inf') # Initialize distance to infinite
    for node in node_list: # Loop through node list
        d = euclid_dist(node, new_node) # Distance between node and new_node
        if d < shortDis: # Store the node with the smallest distance
            nearest_node = node
            shortDis = d 
    return nearest_node

def traverse_nodes(goal_node):
    """
        Find shortest path from start_node to goal_node by traversing

        Inputs
        -------------
        goal_node - (Node) The starting point for back-traversal is the goal node.

        Outputs
        --------------
        path - (list of Node) A list of nodes in order from the start to the goal.
    """
    cur_node = goal_node # Start at goal_node
    path = [] # Initialize an empty list for storing nodes along the path
    # Traverse nodes until reaching the start node (cur_node.parent = None)
    while cur_node:                
        path.append(cur_node) # Append the current node to the list
        cur_node = cur_node.parent # Move to the parent node
    path.reverse() # Reverse list to start from the goal_node
    return path

def euclid_dist(node_1, node_2):
    # Calculate euclidean distance between start and goal
    return math.sqrt((node_2.x-node_1.x)**2 + (node_2.y-node_1.y)**2)

def find_neighbors(rrt_dubins, new_node):
    """
        Find all neighboring nodes within a defined radius

        Inputs
        -------------
        rrt_dubins - (RRT_DUBINS_PROBLEM) Class conatining the planning problem specification
        new_node - (Node) Node that neighbors were found for

        Outputs
        --------------
        neighbor_node - (list of Node) A list of all neighboring nodes
    """
    n = len(rrt_dubins.node_list) + 1                    
    neighbor_node = [] # Intialize empty list to store neighbor nodes
    search_radius = (rrt_dubins.x_lim[1]-rrt_dubins.x_lim[0])**2 + (rrt_dubins.y_lim[1]-rrt_dubins.y_lim[0])**2 
    step_len = euclid_dist(rrt_dubins.start, rrt_dubins.goal)
    r = min(search_radius * math.sqrt((math.log(n)) / n), step_len)

    # Loop through node_list and find nodes within radius of new_node
    for node in rrt_dubins.node_list:
        if node.is_state_identical(new_node): # Node cannot be neighbor of itself
            continue                        
        d = euclid_dist(node, new_node)
        if d < r: # If node is within radius, add to neighbor_node list
            neighbor_node.append(node)
    return neighbor_node

def find_cheapest_neighbor(new_node, neighbor_node, rrt_dubins):
    """
        Find the lowest cost with new_node added

        Inputs
        -------------
        new_node - (Node) Node to find cheapest neighbor for 
        neighbor_node - (list of Node) List of all neighbors for new_node
        rrt_dubins - (RRT_DUBINS_PROBLEM) Class conatining the planning problem specification

        Outputs
        --------------
        cheapest_neighbor - (Node) Neighbor with the lowest cost when connected to new_node 
    """
    lowest_cost = float('inf') # Initialize cost to infinite 
    cheapest_neighbor = None # Initialize cheapest_neighbor to None
    for node in neighbor_node: # Iterate through neighbor_node list 
        # Update new_node with propogate
        new_node = rrt_dubins.propogate(node, new_node)
        if not new_node:
            continue
        # Check if path to new node has collisions
        if not rrt_dubins.check_collision(new_node):
            continue
        # If new cost-to-come is lower, update cheapest node
        if new_node.cost < lowest_cost:
            cheapest_neighbor = node
            lowest_cost = new_node.cost    
    if not cheapest_neighbor: # If no path, return cheapest node as None
        return
    return cheapest_neighbor

def rewire_node(node, new_node, rrt_dubins):
    """
        Rewire neighboring node of new_node if it has a lower cost

        Inputs
        -------------
        node - (Node) Neighbor node of new_node
        new_node - (Node) Node for which neighbors were found
        rrt_dubins - (RRT_DUBINS_PROBLEM) Class conatining the planning problem specification

        Outputs
        --------------
        node - (Node) RRT_DUBINS Node updated
    """
    cur_cost = node.cost # Initialize current cost
    cur_node = rrt_dubins.propogate(new_node, node) # Initialize current node
    if not rrt_dubins.check_collision(cur_node): # Return original node if collision
        return node    
    if cur_node.cost < cur_cost: # If lower cost, rewire with new_node
        node.parent = new_node
        node.cost = cur_node.cost
        node.path_x = cur_node.path_x
        node.path_y = cur_node.path_y
        node.path_yaw = cur_node.path_yaw
    return node
