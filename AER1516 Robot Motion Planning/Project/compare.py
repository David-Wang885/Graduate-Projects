import numpy as np
import time
import matplotlib.pyplot as plt
import dubins_path_problem as dpp
import bi_rrt_planner as bi
import seaborn as sns

def main():
    print("Executing: " + __file__)
    # ====Search Path with RRT and RRT*====
    obstacleList = [
        (3, 8, 1),
        (5, 2, 1.5),
        (7, 4, 1),
        (11, 3, 2),
        (14, 6, 1.5),
        (1, 12, 2),
        (0, 5, 1)
    ]  # [x,y,size(radius)]

    # Set Initial parameters
    start = [12.0, 12.0, np.deg2rad(-40.0)]
    goal = [1.0, 1.0, np.deg2rad(130.0)]

    rrt_dubins = dpp.RRT_dubins_problem(start = start, goal = goal, \
                                    obstacle_list = obstacleList, \
                                    map_area = [-5.0, 16.0, -5.0, 16.0], \
                                    max_iter=10000)
    
    bi_rrt_cost_list = []      # initialize to store final path costs
    bi_rrt_time_list = []      # initialize to store path calc. times
    bi_rrt_not_found_list = [] # initialize to store iters with path not found
    # rrt_star_cost_list = []      # initialize to store final path costs
    # rrt_star_time_list = []      # initialize to store path calc. times
    # rrt_star_not_found_list = [] # initialize to store iters with path not found
    # rrt_star_FN_cost_list = []      # initialize to store final path costs
    # rrt_star_FN_time_list = []      # initialize to store path calc. times
    # rrt_star_FN_not_found_list = [] # initialize to store iters with path not found
    # rrt_star_FND_cost_list = []      # initialize to store final path costs
    # rrt_star_FND_time_list = []      # initialize to store path calc. times
    # rrt_star_FND_not_found_list = [] # initialize to store iters with path not found
    np.random.seed(1516)       # seed value

    # solve 1000 random instances of new map using RRT
    for i in range(1000):
        start_time = time.time()
        cost, path = bi.bi_rrt_planner(rrt_dubins, display_map=False)
        elapsed_time = time.time()-start_time
        if cost:
            print("iter: ", i, "distance:", cost)
            bi_rrt_cost_list.append(cost)
            bi_rrt_time_list.append(elapsed_time)

        else:
            print("iter: ", i, "not found")
            bi_rrt_not_found_list.append(i)

    # # solve 1000 random instances of new map using RRT*
    # for i in range(1000):
    #     start_time = time.time()
    #     path_node_list = rrt_dubins.rrt_star_planning(display_map=False)
    #     elapsed_time = time.time()-start_time
    #     if path_node_list:
    #         print("iter: ", i, "distance:", path_node_list[-1].cost)
    #         rrt_star_cost_list.append(path_node_list[-1].cost)
    #         rrt_star_time_list.append(elapsed_time)
    #
    #         # plot the last graph for report
    #         if i == 0:
    #             path = dpp.get_path(path_node_list)
    #             rrt_dubins.draw_graph()
    #             plt.plot([x for (x, y) in path], [y for (x, y) in path], '-r')
    #             plt.grid(True)
    #             plt.pause(0.001) # Necessary for macs
    #             plt.savefig('rrt_star.png', dpi=600)
    #             plt.show()
    #     else:
    #         print("iter: ", i, "not found")
    #         rrt_star_not_found_list.append(i)
    #
    # # solve 1000 random instances of new map using RRT*FN
    # for i in range(1000):
    #     start_time = time.time()
    #     path_node_list = rrt_dubins.rrt_star_FN_planning(display_map=False)
    #     elapsed_time = time.time()-start_time
    #     if path_node_list:
    #         print("iter: ", i, "distance:", path_node_list[-1].cost)
    #         rrt_star_FN_cost_list.append(path_node_list[-1].cost)
    #         rrt_star_FN_time_list.append(elapsed_time)
    #
    #         # plot the last graph for report
    #         if i == 0:
    #             path = dpp.get_path(path_node_list)
    #             rrt_dubins.draw_graph()
    #             plt.plot([x for (x, y) in path], [y for (x, y) in path], '-r')
    #             plt.grid(True)
    #             plt.pause(0.001) # Necessary for macs
    #             plt.savefig('rrt_star.png', dpi=600)
    #             plt.show()
    #     else:
    #         print("iter: ", i, "not found")
    #         rrt_star_FN_not_found_list.append(i)
    #
    # # solve 1000 random instances of new map using RRT*FND
    # for i in range(1000):
    #     start_time = time.time()
    #     path_node_list = rrt_dubins.rrt_star_FND_planning(display_map=False)
    #     elapsed_time = time.time()-start_time
    #     if path_node_list:
    #         print("iter: ", i, "distance:", path_node_list[-1].cost)
    #         rrt_star_FND_cost_list.append(path_node_list[-1].cost)
    #         rrt_star_FND_time_list.append(elapsed_time)
    #
    #         # plot the last graph for report
    #         if i == 0:
    #             path = dpp.get_path(path_node_list)
    #             rrt_dubins.draw_graph()
    #             plt.plot([x for (x, y) in path], [y for (x, y) in path], '-r')
    #             plt.grid(True)
    #             plt.pause(0.001) # Necessary for macs
    #             plt.savefig('rrt_star.png', dpi=600)
    #             plt.show()
    #     else:
    #         print("iter: ", i, "not found")
    #         rrt_star_FN_not_found_list.append(i)

    #Gather Data
    bi_rrt_avg_cost = sum(bi_rrt_cost_list)/len(bi_rrt_cost_list)
    bi_rrt_avg_time = sum(bi_rrt_time_list)/len(bi_rrt_time_list)
    num_bi_rrt_failed = len(bi_rrt_not_found_list)
    # rrt_star_avg_cost = sum(rrt_star_cost_list)/len(rrt_star_cost_list)
    # rrt_star_avg_time = sum(rrt_star_time_list)/len(rrt_star_time_list)
    # num_rrt_star_failed = len(rrt_star_not_found_list)
    # rrt_star_FN_avg_cost = sum(rrt_star_FN_cost_list)/len(rrt_star_FN_cost_list)
    # rrt_star_FN_avg_time = sum(rrt_star_FN_time_list)/len(rrt_star_FN_time_list)
    # num_rrt_star_FN_failed = len(rrt_star_FN_not_found_list)
    # rrt_star_FND_avg_cost = sum(rrt_star_FND_cost_list)/len(rrt_star_FND_cost_list)
    # rrt_star_FND_avg_time = sum(rrt_star_FND_time_list)/len(rrt_star_FND_time_list)
    # num_rrt_star_FND_failed = len(rrt_star_FND_not_found_list)
    print("\n---COMPARISON RESULTS---")
    print("No. failed attempts (RRT vs RRT* vs RRT*FN vs RRT*FND):", num_bi_rrt_failed)
    print("Average calc. time (RRT vs RRT* vs RRT*FN vs RRT*FND):", bi_rrt_avg_time)
    print("Average cost-to-goal (RRT vs RRT* vs RRT*FN vs RRT*FND):", bi_rrt_avg_cost)

    #Plot Figure
    plt.style.use('ggplot')
    fig, ax = plt.subplots(num=3, figsize=(8,5))

    ax.bar([0],[bi_rrt_avg_cost], color='red', label='RRT', width=0.2)
    # ax.bar([0.2],[rrt_star_avg_cost], color='blue', label='RRT*', alpha=0.7, width=0.2)
    # ax.bar([0.4],[rrt_star_FN_avg_cost], color='green', label='RRT*FN', alpha=0.7, width=0.2)
    # ax.bar([0.6],[rrt_star_FND_avg_cost], color='purple', label='RRT*FND', alpha=0.7, width=0.2)
    ax.set_ylabel('Average path length')
    ax.tick_params(axis='x', which='both', bottom=False, labelbottom=False)
    ax.legend(facecolor='white')
    ax.set_title("Comparison of Average Path Length and Calculation Time for RRT, RRT*, RRT*FN, RRT*FND")
    ax2 = ax.twinx()
    ax2.bar([1], [bi_rrt_avg_time], color='red', label='RRT', width=0.2)
    # ax2.bar([1.2], [rrt_star_avg_time], color='blue', label='RRT*', alpha=0.7, width=0.2)
    # ax2.bar([1.4], [rrt_star_FN_avg_time], color='green', label='RRT*FN', alpha=0.7, width=0.2)
    # ax2.bar([1.6], [rrt_star_FND_avg_time], color='purple', label='RRT*FND', alpha=0.7, width=0.2)
    ax2.set_ylabel('Average time')
    ax2.set_yticks(np.arange(0,1.5, 0.1))
    ax2.grid(None)
    plt.savefig('comparison_rrt_rrt_star_rrt_star_FN_rrt_star_FND.png', dpi=600)
    plt.show()

if __name__ == '__main__':
    main()