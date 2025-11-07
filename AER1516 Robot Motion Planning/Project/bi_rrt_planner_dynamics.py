"""
Assignment #2 Template file
"""
import random
import math
import numpy as np
import copy
import matplotlib.pyplot as plt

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


def bi_rrt_planner_dynamics(rrt_dubins, display_map=False):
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
    rrt_dubins_goal = rrt_dubins.goal_dubins()
    rrt_dubins_goal.node_list = [rrt_dubins.goal]
    rrt_dubins.node_list = [rrt_dubins.start]
    # Initialize robot position and the path
    path = find_path(rrt_dubins, rrt_dubins_goal, display_map)
    # opt_path = optimization(path, rrt_dubins)
    robot_path = [(rrt_dubins.start.x, rrt_dubins.start.y)]
    robot_cost = 0
    step = 1

    while (rrt_dubins.start.x - rrt_dubins.goal.x) < 0.05 or (rrt_dubins.start.y - rrt_dubins.goal.y) < 0.05:
        i += 1

        # Update obstacle
        rrt_dubins.obstacle_list = update_obstacle(rrt_dubins)

        # If our previous path is not valid anymore, find a new page
        while not path_valid(rrt_dubins, path):
            path = find_path(rrt_dubins, rrt_dubins_goal)
            step = 1
        # opt_path = optimization(path, rrt_dubins)
        # Update robot's position as new start of the rrt_dubins and rrt_dubins_goal
        rrt_dubins.start.x = path[step][0]
        rrt_dubins.start.y = path[step][1]
        robot_path.append((path[step][0], path[step][1]))
        if step >= len(path)-1:
            for i in range(len(robot_path) - 1):
                distance = np.linalg.norm(np.array(robot_path[i + 1]) - np.array(robot_path[i]))
                robot_cost += distance
            return robot_cost, robot_path
        step += 1

        # draw_both(rrt_dubins, rrt_dubins_goal)
        # plt.plot([x for (x, y) in path], [y for (x, y) in path], '-r')
        # plt.plot([x for (x, y) in robot_path], [y for (x, y) in robot_path], '-b')
        # plt.plot(rrt_dubins.start.x, rrt_dubins.start.y, 'xb')
        # plt.grid(True)
        # plt.pause(0.001)  # Necessary for macs
        # plt.draw()
        # plt.savefig('./fig/' + str(i) + '.jpg')

    if i == rrt_dubins.max_iter:
        print('reached max iterations')

    # Return path, but cannot find a path with max iterations reached
    return robot_cost, robot_path


def update_obstacle(rrt_dubins):
    obstacle_list = rrt_dubins.obstacle_list
    new_obstacle_list = []
    max_x = rrt_dubins.x_lim[1]
    max_y = rrt_dubins.y_lim[1]
    min_x = rrt_dubins.x_lim[0]
    min_y = rrt_dubins.y_lim[0]
    for (x, y, r, (dx, dy)) in obstacle_list:
        # Update the y coordinate based on direction
        new_x = x + dx
        new_y = y + dy

        if new_x + r > max_x or new_x - r < min_x or new_y + r > max_y or new_y - r < min_y or math.dist(np.array([new_x, new_y]), np.array([rrt_dubins.start.x, rrt_dubins.start.x])) < r+0.05 or math.dist(np.array([new_x, new_y]), np.array([rrt_dubins.goal.x, rrt_dubins.goal.y])) < r+0.05:
            # Reverse direction if hitting boundaries
            dx *= -1
            dy *= -1
            # Adjust position to stay within bounds

        new_x = x + dx
        new_y = y + dy

        # Append the updated obstacle
        new_obstacle_list.append((new_x, new_y, r, (dx, dy)))
    return new_obstacle_list


def path_valid(rrt_dubins, path):
    robot_idx = 0
    for i in range(len(path)):
        if abs(path[i][0] - rrt_dubins.start.x) < 0.001 and abs(path[i][1] - rrt_dubins.start.y) < 0.001:
            robot_idx = i
    for (ox, oy, size, move) in rrt_dubins.obstacle_list:
        dx_list = [ox - x for x in path[robot_idx:, 0]]
        dy_list = [oy - y for y in path[robot_idx:, 1]]
        d_list = [dx * dx + dy * dy for (dx, dy) in zip(dx_list, dy_list)]

        if min(d_list) <= size ** 2:
            return False  # collision

    return True  # safe


def find_path(rrt_dubins, rrt_dubins_goal, display_map=False):
    i = 0
    smallx = rrt_dubins.x_lim[0]
    largex = rrt_dubins.x_lim[1]
    smally = rrt_dubins.y_lim[0]
    largey = rrt_dubins.y_lim[1]

    while i < rrt_dubins.max_iter:
        i += 1
        # Random x, y with 1 decimal place
        random_x = np.around((largex - smallx) * np.random.rand(1) + smallx, 1)
        random_y = np.around((largey - smally) * np.random.rand(1) + smally, 1)
        random_yaw = np.deg2rad(np.around(360 * np.random.rand(1), 1))  # between (0, 360)
        rand_state = np.concatenate([random_x, random_y, random_yaw])
        new_node = rrt_dubins.Node(rand_state[0], rand_state[1], rand_state[2])
        new_node_goal = rrt_dubins.Node(rand_state[0], rand_state[1], rand_state[2])

        # Try to connect the random node to the rrt_dubins tree
        best_neighbor = None
        lowest_cost = np.infty
        for node in rrt_dubins.node_list:
            straight_propogate(node, new_node)
            if rrt_dubins.check_collision(new_node) and new_node.cost < lowest_cost:
                best_neighbor = node
                lowest_cost = new_node.cost
        if best_neighbor:
            straight_propogate(best_neighbor, new_node)
            rrt_dubins.node_list.append(new_node)

        # Repeat for the rrt_dubins_goal
        best_neighbor_goal = None
        lowest_cost_goal = np.infty
        for node in rrt_dubins_goal.node_list:
            straight_propogate(node, new_node_goal)
            if rrt_dubins_goal.check_collision(new_node_goal) and new_node_goal.cost < lowest_cost_goal:
                best_neighbor_goal = node
                lowest_cost_goal = new_node_goal.cost
        if best_neighbor_goal:
            straight_propogate(best_neighbor_goal, new_node_goal)
            rrt_dubins_goal.node_list.append(new_node_goal)

        # Check whether the two trees are connected
        if trees_connected(rrt_dubins, rrt_dubins_goal):
            # Join the goal tree to the original tree
            joined_tree = join_tree(rrt_dubins, rrt_dubins_goal)
            # print("Iters:", i, ", number of nodes:", len(rrt_dubins.node_list))

            path_node_list = traverse_nodes(joined_tree.node_list[-1])

            path = []
            for node in path_node_list[1:]:
                for (ix, iy) in zip(node.path_x, node.path_y):
                    path.append([ix, iy])
                path.append([node.x, node.y])

            path = np.array(path)

            return path


def optimization(path, rrt):
    opt_path = [(path[0][0], path[0][1])]
    i = j = 0
    while j < len(path)-1:
        curr_ver = opt_path[-1]
        c = collision(curr_ver, path[j + 1], rrt)
        if not c:
            j += 1
            continue
        else:
            p = closest_point(curr_ver, path[j], c)
            if p == curr_ver:
                point = np.linspace(np.array(curr_ver), path[j], 100)[1]
                opt_path.append((point[0], point[1]))
            else:
                x_vals = np.linspace(curr_ver[0], p[0], 100)[1:]
                y_vals = np.linspace(curr_ver[1], p[1], 100)[1:]
                points = [(x, y) for x, y in zip(x_vals, y_vals)]
                opt_path += points
    if opt_path[-1] != (path[-1][0], path[-1][1]):
        x_vals = np.linspace(opt_path[-1][0], path[-1][0], 100)[1:]
        y_vals = np.linspace(opt_path[-1][1], path[-1][1], 100)[1:]
        points = [(x, y) for x, y in zip(x_vals, y_vals)]
        opt_path += points
    return np.array(opt_path)


def closest_point(start, end, point):
    point = np.array(point)
    line_start = np.array(start)
    line_end = np.array(end)
    line = np.linspace(line_start, line_end, 100)
    closest = line[1]
    distance = np.infty
    for i in range(2, len(line)):
        if np.linalg.norm(line[i]-point) < distance:
            distance = np.linalg.norm(line[i]-point)
            closest = line[i]
    return (closest[0], closest[1])


def collision(startpoint, endpoint, rrt):
    x_vals = np.linspace(startpoint[0], endpoint[0], 100)
    y_vals = np.linspace(startpoint[1], endpoint[1], 100)

    for (ox, oy, size, move) in rrt.obstacle_list:
        dx_list = [ox - x for x in x_vals]
        dy_list = [oy - y for y in y_vals]
        d_list = [dx * dx + dy * dy for (dx, dy) in zip(dx_list, dy_list)]

        if min(d_list) <= size ** 2:
            return (ox, oy)  # collision

    return False  # safe


def draw_both(rrt_dubins, rrt_dubins_goal):
    plt.clf()
    # for stopping simulation with the esc key.
    plt.gcf().canvas.mpl_connect('key_release_event',
            lambda event: [exit(0) if event.key == 'escape' else None])

    for node in rrt_dubins.node_list:
        if node.parent:
            plt.plot(node.path_x, node.path_y, "-g")
    for node in rrt_dubins_goal.node_list:
        if node.parent:
            plt.plot(node.path_x, node.path_y, "-g")

    for (ox, oy, size, move) in rrt_dubins.obstacle_list:
        rrt_dubins.plot_circle(ox, oy, size)

    plt.plot(rrt_dubins.start.x, rrt_dubins.start.y, "xr")
    plt.plot(rrt_dubins.goal.x, rrt_dubins.goal.y, "xr")
    plt.axis([rrt_dubins.x_lim[0] - 2, rrt_dubins.x_lim[1] + 2, \
                rrt_dubins.y_lim[0] - 2, rrt_dubins.y_lim[1] + 2])
    plt.grid(True)
    plt.pause(0.01) # Required for Macs


def straight_propogate(from_node, to_node):
    fx = from_node.x
    fy = from_node.y
    tx = to_node.x
    ty = to_node.y
    yaw = 0
    cost = np.linalg.norm(np.array([tx-fx, ty-fy]))

    to_node.path_x = np.linspace(fx, tx, num=100)
    to_node.path_y = np.linspace(fy, ty, num=100)
    to_node.cost = from_node.cost + cost
    to_node.parent = from_node

    return None


def mod2pi(theta):
    return theta - 2.0 * math.pi * math.floor(theta / 2.0 / math.pi)


def trees_connected(rrt_dubins, rrt_dubins_goal):
    for node in rrt_dubins.node_list:
        for node_goal in rrt_dubins_goal.node_list:
            if abs(node.x - node_goal.x) < 0.001 and abs(node.y - node_goal.y) < 0.001:
                return True
    return False


def join_tree(rrt_dubins, rrt_dubins_goal):
    joined_tree = rrt_dubins.goal_dubins()
    joined_tree.node_list = rrt_dubins.node_list[:]
    cur_node = rrt_dubins_goal.node_list[-1]
    cur_node.cost = rrt_dubins.node_list[-1].cost
    total_cost = rrt_dubins.node_list[-1].cost + rrt_dubins_goal.node_list[-1].cost
    while cur_node.parent:
        new_node = copy.deepcopy(cur_node)
        new_node.x = cur_node.parent.x
        new_node.y = cur_node.parent.y
        new_node.path_x = cur_node.path_x[::-1]
        new_node.path_y = cur_node.path_y[::-1]
        new_node.cost = rrt_dubins.node_list[-1].cost + cur_node.cost - cur_node.parent.cost
        new_node.parent = rrt_dubins.node_list[-1]
        joined_tree.node_list.append(new_node)
        cur_node = cur_node.parent
    joined_tree.node_list[-1].cost = total_cost
    return joined_tree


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
