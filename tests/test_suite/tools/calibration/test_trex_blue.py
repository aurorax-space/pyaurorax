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

import datetime
import pytest
import numpy as np
from pyucalgarysrs import CalibrationGenerationInfo
from pyaurorax.data.ucalgary import Calibration


def __get_calibration(**kwargs):
    return Calibration(
        filename="",
        detector_uid="815",
        version="v01",
        generation_info=CalibrationGenerationInfo(valid_interval_start=datetime.datetime(2021, 9, 30)),
        **kwargs,
    )


@pytest.fixture(scope="module")
def trex_blue_calibration_data():
    # dark template with a gradient, and images made of the template, an offset
    # that differs for each frame, and a patch of signal in the middle
    rng = np.random.default_rng(0)
    dark_template = (400.0 + np.arange(270)[:, np.newaxis] + np.zeros((270, 320))).astype(np.float32)
    signal = np.zeros((270, 320))
    signal[100:170, 120:200] = 300.0
    offsets = np.array([10.0, 25.0, 40.0])
    raw_data = np.empty((270, 320, 3), dtype=np.uint16)
    for i in range(0, 3):
        raw_data[:, :, i] = np.round(dark_template + offsets[i] + signal + rng.normal(0, 2, (270, 320)))
    flat_field_multiplier = np.full((270, 320), 1.5)
    flat_field_multiplier[:, 0:40] = 0.0
    return {
        "raw_data": raw_data,
        "signal": signal,
        "dark_template_data": __get_calibration(dark_template=dark_template),
        "flatfield_data": __get_calibration(flat_field_multiplier=flat_field_multiplier),
        "rayleighs_data": __get_calibration(rayleighs_perdn_persecond=6.16),
    }


@pytest.mark.tools
def test_simple(at, trex_blue_calibration_data):
    calibrated_data = at.calibration.trex_blue(
        trex_blue_calibration_data["raw_data"],
        cal_flatfield=trex_blue_calibration_data["flatfield_data"],
        cal_rayleighs=trex_blue_calibration_data["rayleighs_data"],
        cal_dark_template=trex_blue_calibration_data["dark_template_data"],
    )
    assert calibrated_data.shape == trex_blue_calibration_data["raw_data"].shape
    assert calibrated_data.dtype == np.float32

    # check the values
    expected = trex_blue_calibration_data["signal"] * 1.5 * 6.16 / 2.98952
    expected[:, 0:40] = 0.0
    for i in range(0, 3):
        assert np.abs(np.mean(calibrated_data[100:170, 120:200, i]) - expected[135, 160]) < 2.0
        assert np.abs(np.mean(calibrated_data[200:, 200:, i])) < 2.0
        assert np.all(calibrated_data[:, 0:40, i] == 0.0)


@pytest.mark.tools
def test_single_image(at, trex_blue_calibration_data):
    calibrated_data = at.calibration.trex_blue(
        trex_blue_calibration_data["raw_data"][:, :, 0],
        cal_flatfield=trex_blue_calibration_data["flatfield_data"],
        cal_rayleighs=trex_blue_calibration_data["rayleighs_data"],
        cal_dark_template=trex_blue_calibration_data["dark_template_data"],
    )
    assert calibrated_data.shape == trex_blue_calibration_data["raw_data"][:, :, 0].shape


@pytest.mark.tools
def test_dark_frame_correction(at, trex_blue_calibration_data):
    calibrated_data = at.calibration.trex_blue(
        trex_blue_calibration_data["raw_data"],
        cal_dark_template=trex_blue_calibration_data["dark_template_data"],
        step_flatfield_calibration=False,
        step_rayleighs_calibration=False,
    )
    assert calibrated_data.shape == trex_blue_calibration_data["raw_data"].shape
    assert calibrated_data.dtype == np.float32

    # the template and the offset of each frame are removed, leaving the signal
    for i in range(0, 3):
        assert np.abs(np.mean(calibrated_data[:, :, i] - trex_blue_calibration_data["signal"])) < 1.0
        assert np.abs(np.mean(calibrated_data[100:170, 120:200, i]) - 300.0) < 1.0


@pytest.mark.tools
def test_no_steps(at, trex_blue_calibration_data):
    calibrated_data = at.calibration.trex_blue(
        trex_blue_calibration_data["raw_data"],
        step_dark_frame_correction=False,
        step_flatfield_calibration=False,
        step_rayleighs_calibration=False,
    )
    assert calibrated_data.dtype == trex_blue_calibration_data["raw_data"].dtype
    assert np.array_equal(calibrated_data, trex_blue_calibration_data["raw_data"])


@pytest.mark.tools
def test_bad_dark_template_arg(at, trex_blue_calibration_data):
    with pytest.raises(ValueError) as e_info:
        _ = at.calibration.trex_blue(
            trex_blue_calibration_data["raw_data"],
            step_dark_frame_correction=True,
            step_flatfield_calibration=False,
            step_rayleighs_calibration=False,
        )
    assert "The cal_dark_template parameter must be supplied to perform the dark frame correction step" in str(e_info)


@pytest.mark.tools
def test_bad_flatfield_arg(at, trex_blue_calibration_data):
    with pytest.raises(ValueError) as e_info:
        _ = at.calibration.trex_blue(
            trex_blue_calibration_data["raw_data"],
            step_dark_frame_correction=False,
            step_flatfield_calibration=True,
            step_rayleighs_calibration=False,
        )
    assert "The cal_flatfield parameter must be supplied to perform the flatfield correction step" in str(e_info)


@pytest.mark.tools
def test_bad_rayleighs_arg(at, trex_blue_calibration_data):
    with pytest.raises(ValueError) as e_info:
        _ = at.calibration.trex_blue(
            trex_blue_calibration_data["raw_data"],
            step_dark_frame_correction=False,
            step_flatfield_calibration=False,
            step_rayleighs_calibration=True,
        )
    assert "The cal_rayleighs parameter must be supplied to perform the rayleighs conversion step" in str(e_info)
