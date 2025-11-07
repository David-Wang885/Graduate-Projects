from dubins_path_problem import *
import numpy as np
import matplotlib.pyplot as plt

# Define list
rrt = []
rrt_star = []
rrt_failed = 0
rrt_star_failed = 0

# Define obstacle
obstacleList = [
    (5, 5, 1),
    (3, 6, 2),
    (3, 8, 2),
    (3, 10, 2),
    (7, 5, 2),
    (9, 5, 2)
]  # [x,y,size(radius)]

# Set Initial parameters
start = [0.0, 0.0, np.deg2rad(-50.0)]
goal = [10.0, 10.0, np.deg2rad(50.0)]


for i in range(1000):
    rrt_dubins = RRT_dubins_problem(start=start, goal=goal, \
                                    obstacle_list=obstacleList, \
                                    map_area=[-2.0, 15.0, -2.0, 15.0], \
                                    max_iter=200)
    path_rrt = rrt_dubins.rrt_planning()
    rrt.append(path_rrt[-1].cost)
    print("Iteration: ", i)
    if not path_rrt:
        rrt_failed += 1

for i in range(1000):
    rrt_dubins = RRT_dubins_problem(start=start, goal=goal, \
                                    obstacle_list=obstacleList, \
                                    map_area=[-2.0, 15.0, -2.0, 15.0], \
                                    max_iter=200)
    path_rrt_star = rrt_dubins.rrt_star_planning()
    rrt_star.append(path_rrt_star[-1].cost)
    print("Iteration: ", i)
    if not path_rrt_star:
        rrt_star_failed += 1

print(np.mean(rrt))
print(np.mean(rrt_star))

fig, ax = plt.subplots(num=3, figsize=(8,5))
ax.bar([0], [np.mean(rrt)], label='RRT', width=0.2)
ax.bar([1], [np.mean(rrt_star)], label='RRT*', width=0.2)
plt.savefig('comparison_rrt_rrt_star.png', dpi=600)
plt.show()


