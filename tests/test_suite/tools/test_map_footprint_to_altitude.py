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

TIMESTAMP = datetime.datetime(2020, 1, 1)


@pytest.mark.tools
def test_known_value(at):
    lats, lons = at.map_footprint_to_altitude([65.0], [-95.0], TIMESTAMP, from_altitude_km=100.0, to_altitude_km=230.0)
    assert abs(lats[0] - 64.866) < 0.005
    assert abs(lons[0] - (-94.980)) < 0.005


@pytest.mark.tools
def test_same_altitude(at):
    lats, lons = at.map_footprint_to_altitude([65.0, 70.0], [-95.0, 179.99], TIMESTAMP, from_altitude_km=150.0, to_altitude_km=150.0)
    assert np.allclose(lats, [65.0, 70.0], atol=1e-9)
    assert np.allclose(lons, [-95.0, 179.99], atol=1e-9)


@pytest.mark.tools
def test_there_and_back(at):
    up_lats, up_lons = at.map_footprint_to_altitude([65.0, -70.0], [-95.0, 100.0], TIMESTAMP, from_altitude_km=100.0, to_altitude_km=230.0)
    lats, lons = at.map_footprint_to_altitude(up_lats, up_lons, TIMESTAMP, from_altitude_km=230.0, to_altitude_km=100.0)
    assert np.allclose(lats, [65.0, -70.0], atol=1e-3)
    assert np.allclose(lons, [-95.0, 100.0], atol=1e-3)


@pytest.mark.tools
def test_nan_passthrough(at):
    lats, lons = at.map_footprint_to_altitude([65.0, np.nan], [-95.0, -95.0], TIMESTAMP, from_altitude_km=100.0, to_altitude_km=230.0)
    assert np.isfinite(lats[0])
    assert np.isnan(lats[1])
    assert np.isnan(lons[1])

    lats, lons = at.map_footprint_to_altitude([np.nan], [np.nan], TIMESTAMP, from_altitude_km=100.0, to_altitude_km=230.0)
    assert np.isnan(lats[0])
    assert np.isnan(lons[0])


@pytest.mark.tools
def test_shape_mismatch(at):
    with pytest.raises(ValueError):
        at.map_footprint_to_altitude([65.0, 66.0], [-95.0], TIMESTAMP, from_altitude_km=100.0, to_altitude_km=230.0)


@pytest.mark.tools
def test_bad_altitude(at):
    with pytest.raises(ValueError):
        at.map_footprint_to_altitude([65.0], [-95.0], TIMESTAMP, from_altitude_km=100.0, to_altitude_km=2500.0)
