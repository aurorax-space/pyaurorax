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
import aacgmv2


def __to_unit_vectors(lats, lons):
    lat_rad = np.radians(lats)
    lon_rad = np.radians(lons)
    return np.stack([np.cos(lat_rad) * np.cos(lon_rad), np.cos(lat_rad) * np.sin(lon_rad), np.sin(lat_rad)])


def map_footprint_to_altitude(lats, lons, timestamp, from_altitude_km, to_altitude_km):
    # to float arrays; None and NaN pass through as NaN
    lats = np.asarray(lats, dtype=float)
    lons = np.asarray(lons, dtype=float)
    if (lats.shape != lons.shape):
        raise ValueError("lats and lons must have the same shape")

    # check altitudes, the AACGM coefficients are valid from 0 to 2000 km
    for altitude_km in (from_altitude_km, to_altitude_km):
        if (altitude_km < 0.0 or altitude_km > 2000.0):
            raise ValueError("Altitudes must be between 0 and 2000 km")

    # init output, we only work on the points that are real numbers
    mapped_lats = np.full(lats.shape, np.nan)
    mapped_lons = np.full(lons.shape, np.nan)
    good_idx = np.isfinite(lats) & np.isfinite(lons)
    if not (good_idx.any()):
        return mapped_lats, mapped_lons
    lats_good = lats[good_idx]
    lons_good = lons[good_idx]
    from_alts = np.full(lats_good.shape, float(from_altitude_km))
    to_alts = np.full(lats_good.shape, float(to_altitude_km))

    # convert to magnetic coords, which are constant along a field line
    mag_lats, mag_lons, _ = aacgmv2.convert_latlon_arr(lats_good, lons_good, from_alts, timestamp, method_code="G2A")

    # convert back to geographic coords at both altitudes
    #
    # NOTE: AACGM does not invert exactly, converting there and back at a single altitude
    # can land a few km from the starting point. So, we apply the difference between the two
    # altitudes to the input points, instead of using the converted points directly.
    from_lats, from_lons, _ = aacgmv2.convert_latlon_arr(mag_lats, mag_lons, from_alts, timestamp, method_code="A2G")
    to_lats, to_lons, _ = aacgmv2.convert_latlon_arr(mag_lats, mag_lons, to_alts, timestamp, method_code="A2G")

    # apply the difference, using unit vectors so the poles and +/-180 longitude are handled
    vectors = __to_unit_vectors(lats_good, lons_good) + __to_unit_vectors(to_lats, to_lons) - __to_unit_vectors(from_lats, from_lons)
    mapped_lats[good_idx] = np.degrees(np.arctan2(vectors[2], np.hypot(vectors[0], vectors[1])))
    mapped_lons[good_idx] = np.degrees(np.arctan2(vectors[1], vectors[0]))

    # return
    return mapped_lats, mapped_lons
