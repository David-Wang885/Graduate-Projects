import numpy as np
from matplotlib import pyplot as plt
import pandas as pd
from scipy.spatial import KDTree


def load_point_cloud(path):
    # Load the point cloud data (do NOT change this function!)
    data = pd.read_csv(path, header=None)
    point_cloud = data.to_numpy()
    return point_cloud


def nearest_search(pcd_source, pcd_target):
    tree = KDTree(pcd_target)
    _, idx = tree.query(pcd_source)
    corr_source = pcd_source
    corr_target = pcd_target[idx]
    dis = np.linalg.norm(corr_source - corr_target, axis=1)
    ec_dist_mean = np.mean(dis)
    return corr_source, corr_target, ec_dist_mean


def estimate_pose(corr_source, corr_target):
    # Find the center of target and source and normalized them wrt to the center
    c_source = np.mean(corr_source, axis=0)
    c_target = np.mean(corr_target, axis=0)
    n_source = corr_source - c_source
    n_target = corr_target - c_target

    # Use SVD and compute the rotation R
    H = np.dot(n_source.T, n_target)
    U, _, Vt = np.linalg.svd(H)
    R = np.dot(Vt.T, U.T)

    # Compute the translation vector t
    t = n_target - np.dot(R, n_source)
    pose = np.identity(4)
    pose[:3, :3] = R
    pose[:3, 3] = t
    translation_x = pose[0][3]
    translation_y = pose[1][3]
    translation_z = pose[2][3]
    return pose, translation_x, translation_y, translation_z


def icp(pcd_source, pcd_target):
    pose_lst = []
    ec_lst = []
    ite = 30

    corr_s, corr_t, _ = nearest_search(pcd_source, pcd_target)

    for i in range(ite):
        pose, tx, ty, tz = estimate_pose(corr_s, corr_t)
        # Step 2: Apply Pose to Source Points
        t_source_points = np.dot(pcd_source, pose[:3, :3].T) + pose[:3, 3]

        # Step 3: Perform Nearest Neighbor Search
        corr_s, corr_t, ec = nearest_search(t_source_points, corr_t)

        # Store the current pose in the history
        pose_lst.append(pose)
        ec_lst.append(ec)

    return pose




def main():
    # Dataset and ground truth poses
    #########################################################################################
    # Training and test data (3 pairs in total)
    train_file = ['bunny', 'dragon']
    test_file = ['armadillo']

    # Ground truth pose (from training data only, used for validating your implementation)
    GT_poses = []
    gt_pose = [0.8738,-0.1128,-0.4731,24.7571,
            0.1099,0.9934,-0.0339,4.5644,
            0.4738,-0.0224,0.8804,10.8654,
            0.0,0.0,0.0,1.0]
    gt_pose = np.array(gt_pose).reshape([4,4])
    GT_poses.append(gt_pose)
    gt_pose = [0.7095,-0.3180,0.6289,46.3636,
               0.3194,0.9406,0.1153,3.3165,
               -0.6282,0.1191,0.7689,-6.4642,
               0.0,0.0,0.0,1.0]
    gt_pose = np.array(gt_pose).reshape([4,4])
    GT_poses.append(gt_pose)
    #########################################################################################



    # Training (validate your algorithm)
    ##########################################################################################################
    for i in range(2):
        # Load data
        path_source = './training/' + train_file[i] + '_source.csv'
        path_target = './training/' + train_file[i] + '_target.csv'
        pcd_source = load_point_cloud(path_source)
        pcd_target = load_point_cloud(path_target)
        gt_pose_i = GT_poses[i]

        # Visualize the point clouds before the registration
        ax = plt.axes(projection='3d')
        ax.scatter3D(pcd_source[:,0], pcd_source[:,1], pcd_source[:,2], cmap='Greens')
        ax.scatter3D(pcd_target[:,0], pcd_target[:,1], pcd_target[:,2], cmap='Reds')
        plt.legend(["Source Point Cloud" , "Target Point Cloud"])
        ax.set_title('Point Clouds Before Registration')
        plt.show()



        # TODO: Use your implemented ICP algorithm to get the estimated 6D pose (from source to target point cloud)
        pose = icp(pcd_source, pcd_target)

        # Transform the point cloud
        # TODO: Replace the ground truth pose with your computed pose and transform the source point cloud
        pts = np.vstack([np.transpose(pcd_source), np.ones(len(pcd_source))])
        cloud_registered = np.matmul(pose, pts)
        cloud_registered = np.transpose(cloud_registered[0:3, :])

        # TODO: Evaluate the rotation and translation error of your estimated 6D pose with the ground truth pose


        # Visualize the point clouds after the registration
        ax = plt.axes(projection='3d')
        ax.scatter3D(cloud_registered[:,0], cloud_registered[:,1], cloud_registered[:,2], cmap='Greens')
        ax.scatter3D(pcd_target[:,0], pcd_target[:,1], pcd_target[:,2], cmap='Reds')
        plt.legend(["Transformed Source Point Cloud", "Target Point Cloud"])
        ax.set_title('Point Clouds After Registration')
        plt.show()
    ##########################################################################################################



    # Test
    ####################################################################################
    for i in range(1):
        # Load data
        path_source = './test/' + test_file[i] + '_source.csv'
        path_target = './test/' + test_file[i] + '_target.csv'
        pcd_source = load_point_cloud(path_source)
        pcd_target = load_point_cloud(path_target)

        # Visualize the point clouds before the registration
        ax = plt.axes(projection='3d')
        ax.scatter3D(pcd_source[:,0], pcd_source[:,1], pcd_source[:,2], cmap='Greens')
        ax.scatter3D(pcd_target[:,0], pcd_target[:,1], pcd_target[:,2], cmap='Reds')
        plt.legend(["Source Point Cloud" , "Target Point Cloud"])
        ax.set_title('Point Clouds Before Registration')
        plt.show()

        # TODO: Use your implemented ICP algorithm to get the estimated 6D pose (from source to target point cloud)
        # pose = icp(pcd_source, pcd_target)

        # TODO: Show your outputs in the report
        # TODO: 1. Show your estimated 6D pose (4x4 transformation matrix)
        # TODO: 2. Visualize the registered point cloud and the target point cloud



if __name__ == '__main__':
    main()