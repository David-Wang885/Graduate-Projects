import os
import sys

import cv2
import numpy as np
from kitti_dataHandler import *
import matplotlib.pyplot as plt


def precision_and_recall(est_segmentation, gt_segmentation):
    if est_segmentation.shape != gt_segmentation.shape:
        raise IndexError('Estimation Segmentation and Ground True Segmentation are having different shape.')

    est_flatten = est_segmentation.flatten()
    gt_flatten = gt_segmentation.flatten()

    tp = np.sum((gt_flatten == 1) & (est_flatten == 1))
    fp = np.sum((gt_flatten == 0) & (est_flatten == 1))
    fn = np.sum((gt_flatten == 1) & (est_flatten == 0))

    # Calculate precision and recall
    precision = tp / (tp + fp) if (tp + fp) != 0 else 0
    recall = tp / (tp + fn) if (tp + fn) != 0 else 0

    return [precision, recall]


def main():

    ################
    # Options
    ################
    # Input dir and output dir
    # depth_dir = 'data/test/est_depth'
    # label_dir = 'data/test/est_labels'
    # output_dir = 'data/test/est_segmentation'
    # sample_list = ['000011', '000012', '000013', '000014', '000015']

    depth_dir = 'data/train/est_depth'
    label_dir = 'data/train/est_labels'
    gt_seg_dir = 'data/train/gt_segmentation'
    output_dir = 'data/train/est_segmentation'
    sample_list = ['000001', '000002', '000003', '000004', '000005', '000006', '000007', '000008', '000009', '000010']
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Constant Threshold
    # dep_threshold = np.arange(0, 15.5, 0.5)
    dep_threshold=[1]

    # Percentage Threshold
    # dep_threshold = np.arange(0, 1.05, 0.05)
    ################

    p_and_r = np.zeros((len(dep_threshold)**2, 2))
    for i in range(len(dep_threshold)):
        lower_threshold = dep_threshold[i]

        for j in range(len(dep_threshold)):
            upper_threshold = dep_threshold[j]
            sample_p_and_r = np.zeros((len(sample_list), 2))

            for k in range(len(sample_list)):
                sample_name = sample_list[k]
                # Read gt map
                gt_seg_img_path = os.path.join(gt_seg_dir, sample_name + ".png")
                gt_seg_image = cv2.imread(gt_seg_img_path, cv2.IMREAD_ANYDEPTH).astype(np.float32)

                # Read depth map
                depth_img_path = os.path.join(depth_dir, sample_name + ".png")
                depth_image = cv2.imread(depth_img_path, cv2.IMREAD_ANYDEPTH).astype(np.float32)
                depth_map = depth_image / 256.0

                # Initiate segmentation mask
                seg_mask = np.ones(shape=[depth_map.shape[0], depth_map.shape[1]])

                # Discard depths less than 10cm from the camera
                depth_map[depth_map < 0.1] = 0

                # Read 2d bboxo
                labels = read_labels(label_dir, sample_name)

                # For each bbox
                for label in labels:
                    # Estimate the average depth of the objects
                    ave_dep = np.mean(depth_map[int(label.y1): int(label.y2), int(label.x1): int(label.x2)])

                    # Find the pixels within a certain distance from the centroid
                    for x in range(int(label.y1), int(label.y2)-1):
                        for y in range(int(label.x1), int(label.x2)-1):
                            # For testing on constant threshold
                            # if ave_dep - lower_threshold < depth_map[x][y] < ave_dep + upper_threshold:
                            # Best constant threshold
                            if ave_dep - 4 < depth_map[x][y] < ave_dep + 15:

                            # For testing on percentage threshold
                            # if ave_dep*(1-lower_threshold) < depth_map[x][y] < ave_dep*(1+upper_threshold):
                            # Best percentage threshold
                            # if ave_dep*0.85 < depth_map[x][y] < ave_dep*1.15:

                                seg_mask[x][y] = 0

                sample_p_and_r[k] = precision_and_recall(seg_mask, gt_seg_image)

                # cv2.imshow("Image", seg_mask)
                # cv2.waitKey(0)
                # Save the segmentation mask
                # save_path = os.path.join(output_dir, sample_name + ".png")
                # cv2.imwrite(save_path, seg_mask)

            p_and_r[i*len(dep_threshold)+j] = np.mean(sample_p_and_r, axis=0)

    print(p_and_r)
    idx = np.argmax(p_and_r[:, 0]+p_and_r[:, 1])
    print(idx)
    print(p_and_r[idx])
    print((p_and_r[:, 0]+p_and_r[:, 1])[idx])


if __name__ == '__main__':
    main()
