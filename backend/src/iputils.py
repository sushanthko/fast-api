"""
Image processing utility functions
"""

import cv2
import numpy as np
from sklearn.cluster import KMeans


def select_optimal_k(x: np.ndarray, k_range: np.ndarray) -> int:
    """
    Select the optimum cluster size
    :param x: input data
    :param k_range: cluster size range
    :return: the optimum cluster size
    """
    wss = np.empty(k_range.size)
    for i, k in enumerate(k_range):
        kmeans = perform_kmeans(x, k)
        # wss[i] = ((X - kmeans.cluster_centers_[kmeans.labels_]) ** 2).sum()
        wss[i] = kmeans.inertia_

    slope = (wss[0] - wss[-1]) / (k_range[0] - k_range[-1])
    intercept = wss[0] - slope * k_range[0]
    y = k_range * slope + intercept

    return k_range[(y - wss).argmax()]


def perform_kmeans(x: np.ndarray, k) -> KMeans:
    x = x.reshape((x.shape[1] * x.shape[0], 3))

    kmeans = KMeans(n_clusters=k)
    kmeans.fit(x)

    return kmeans


def generate_segmented_image(image: np.ndarray, centers: np.ndarray, labels: np.ndarray) -> np.ndarray:
    newimage = centers[labels]

    return newimage.reshape(image.shape)


def generate_layer(image: np.ndarray, mask: np.ndarray) -> np.ndarray:
    image[mask == 0] = [0, 0, 0]

    return image


def compute_pixel_area(mask: np.ndarray, thresh=20, maxval=255) -> int:
    threshold = cv2.threshold(mask, thresh, maxval, cv2.THRESH_BINARY)[1]

    return cv2.countNonZero(threshold)
