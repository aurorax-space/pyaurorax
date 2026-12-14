# Copyright 2024 University of Calgary
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import numpy as np
from ...data.ucalgary import Calibration


def perform_dark_frame_correction(images: np.ndarray, size: int) -> np.ndarray:
    """
    This method will perform a dark frame correction by subtracting an average
    of a bottom corner grid from the image (ie. 4x4.).

    NOTE: This is an internal-only used function. It is not publicly exposed.
    """
    # init
    if (len(images.shape) == 2):
        # only a single image, add an axis
        images = images[:, :, np.newaxis]

    # extract NxN box from lower left corner, compute means
    dark_boxes = images[0:size, 0:size, :]
    dark_means = np.mean(dark_boxes, axis=(0, 1))
    dark_means = dark_means.astype(np.int32)

    # apply
    #
    # NOTE: we convert to int32 to avoid lower-bound rollover and allow
    # for negative numbers.
    #
    # TODO: there's definitely some optimization possible here
    images = images.astype(np.int32)
    for i in range(0, images.shape[2]):
        images[:, :, i] = images[:, :, i] - dark_means[i]

    # remove last axis if there's only one image
    if (images.shape[2] == 1):
        images = np.squeeze(images, axis=2)

    # return
    return images


def perform_dark_template_correction(images: np.ndarray, cal_dark_template: Calibration, size: int) -> np.ndarray:
    """
    This method will perform a dark frame correction by subtracting a dark
    template from each image, along with the offset between the image and the
    template. The offset is the mean of the medians of the four corner boxes
    of the image (ie. 16x16) minus the same of the template.

    NOTE: This is an internal-only used function. It is not publicly exposed.
    """
    # add axis if it's a single image
    if (len(images.shape) == 2):
        # only a single image, add an axis
        images = images[:, :, np.newaxis]

    # convert image array to a float array
    images = images.astype(np.float32)
    dark_template = cal_dark_template.dark_template.astype(np.float32)  # type: ignore

    # compute the corner level of the template
    template_level = np.mean([
        np.median(dark_template[0:size, 0:size]),
        np.median(dark_template[0:size, -size:]),
        np.median(dark_template[-size:, 0:size]),
        np.median(dark_template[-size:, -size:]),
    ])

    # for each image, subtract the template and the offset
    for i in range(0, images.shape[-1]):
        image_level = np.mean([
            np.median(images[0:size, 0:size, i]),
            np.median(images[0:size, -size:, i]),
            np.median(images[-size:, 0:size, i]),
            np.median(images[-size:, -size:, i]),
        ])
        images[:, :, i] = images[:, :, i] - dark_template - (image_level - template_level)

    # remove last axis if there's only one image
    if (images.shape[2] == 1):
        images = np.squeeze(images, axis=2)

    # return
    return images


def perform_flatfield_calibration(images: np.ndarray, cal_flatfield: Calibration) -> np.ndarray:
    # add axis if it's a single image
    if (len(images.shape) == 2):
        # only a single image, add an axis
        images = images[:, :, np.newaxis]

    # copy the images so that the supplied array is not modified
    images = images.copy()

    # for each image, apply multiplier
    for i in range(0, images.shape[-1]):
        images[:, :, i] = images[:, :, i] * cal_flatfield.flat_field_multiplier

    # remove last axis if there's only one image
    if (images.shape[2] == 1):
        images = np.squeeze(images, axis=2)

    # return
    return images


def perform_rayleighs_correction(images: np.ndarray, cal_rayleighs: Calibration, exposure_length_sec: float) -> np.ndarray:
    # add axis if it's a single image
    if (len(images.shape) == 2):
        # only a single image, add an axis
        images = images[:, :, np.newaxis]

    # convert image array to a float array
    images = images.astype(np.float32)

    # for each images, apply rayleighs conversion
    for i in range(0, images.shape[-1]):
        images[:, :, i] = images[:, :, i] * cal_rayleighs.rayleighs_perdn_persecond / float(exposure_length_sec)

    # remove last axis if there's only one image
    if (images.shape[2] == 1):
        images = np.squeeze(images, axis=2)

    # return
    return images
