import os
import sys

import cv2
import numpy as np
from kitti_dataHandler import *


def main():

    ################
    # Options
    ################
    # Input dir and output dir
    disp_dir = 'data/test/disparity'
    output_dir = 'data/test/est_depth'
    calib_dir = 'data/test/calib'
    sample_list = ['000011', '000012', '000013', '000014', '000015']
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    ################

    for file in (os.listdir(disp_dir)):
        # Read disparity map
        filename = file.split('.')[0]
        img_path = os.path.join(disp_dir, filename + ".png")
        disp = cv2.imread(img_path, cv2.IMREAD_ANYDEPTH).astype(np.float32)
        disp /= 256.0

        # Read calibration info
        frame_calib = read_frame_calib(calib_dir + '/' + filename + '.txt')

        # Calculate depth (z = f*B/disp)
        stereo_calib = get_stereo_calibration(frame_calib.p2, frame_calib.p3)
        depth = stereo_calib.f * stereo_calib.baseline / disp

        # Discard pixels past 80m
        depth[disp == 0] = 0
        # depth[depth > 80] = 0
        # depth[depth < 0.1] = 0

        # Save depth map
        save_path = os.path.join(output_dir, filename + ".png")
        depth_img = (depth * 256.0).astype(np.uint16)
        cv2.imwrite(save_path, depth_img, [cv2.IMWRITE_PNG_COMPRESSION, 3])


if __name__ == '__main__':
    main()
