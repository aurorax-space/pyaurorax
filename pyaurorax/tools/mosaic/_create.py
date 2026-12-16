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

import pyproj
import cartopy.crs
import cartopy.feature
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.collections
from ..classes.mosaic import Mosaic
from .._scale_intensity import scale_intensity
from ...exceptions import AuroraXError

# globals
__DEFAULT_SCALE_MIN = 0
__DEFAULT_SCALE_MAX = 20000
__DEFAULT_SPECT_SCALE_MIN = 0
__DEFAULT_SPECT_SCALE_MAX = 5000


def create(prepped_data, prepped_skymap, timestamp, cartopy_projection, min_elevation, colormap, spect_colormap, image_intensity_scales,
           spect_intensity_scales):
    # init coordinates transformer
    #
    # To convert from geodetic coordinates onto the map projection, we use pyproj instead
    # of cartopy's native transformations. This is an optimization.
    pyproj_src_proj = pyproj.CRS.from_user_input(cartopy.crs.Geodetic())
    pyproj_des_proj = pyproj.CRS.from_user_input(cartopy_projection)
    transformer = pyproj.Transformer.from_crs(pyproj_src_proj, pyproj_des_proj, always_xy=True)

    # Convert data, skymaps, colormap indicators to lists for iteration purposed
    if not isinstance(prepped_data, list):
        prepped_data = [prepped_data]
    if not isinstance(prepped_skymap, list):
        prepped_skymap = [prepped_skymap]
    if not isinstance(colormap, list):
        if colormap is None:
            colormap = []
            for _ in range(len(prepped_data)):
                colormap.append('gray')
        else:
            colormap = [colormap]
    if not isinstance(min_elevation, list):
        tmp = []
        for _ in range(len(prepped_data)):
            tmp.append(min_elevation)
        min_elevation = tmp
    if spect_intensity_scales is None:
        spect_intensity_scales = (__DEFAULT_SPECT_SCALE_MIN, __DEFAULT_SPECT_SCALE_MAX)

    # Make sure all lists are same length
    if (len(prepped_data) != len(prepped_skymap)):
        raise ValueError("When passing lists of prepped data and prepped skymap, they must be of the same length.")
    if (len(prepped_data) != len(colormap)) or (len(prepped_skymap) != len(colormap)):
        raise ValueError("List of colormaps must have same length as lists of prepped data and prepped skymaps.")

    # Iterate through each set of prepped data, prepped skymap
    img_poly_list = []
    any_spect_data = False
    for mosaic_data_idx in range(len(prepped_data)):
        data = prepped_data[mosaic_data_idx]
        skymap = prepped_skymap[mosaic_data_idx]
        iter_cmap = colormap[mosaic_data_idx]
        min_el = min_elevation[mosaic_data_idx]

        if spect_colormap is None:
            iter_spect_cmap = 'gnuplot2'
        else:
            iter_spect_cmap = spect_colormap

        if isinstance(iter_spect_cmap, list):
            iter_spect_cmap = iter_spect_cmap[0]
        # get sites
        site_list = data.site_uid_list

        # set image intensity scales
        if (image_intensity_scales is None):
            # defaults to scaling all sites between 0-20000
            iter_intensity_scales = {}
            for site_uid in skymap.site_uid_list:
                iter_intensity_scales[site_uid] = [__DEFAULT_SCALE_MIN, __DEFAULT_SCALE_MAX]
        elif (isinstance(image_intensity_scales, list) is True):
            iter_intensity_scales = {}
            for site_uid in site_list:
                iter_intensity_scales[site_uid] = image_intensity_scales
        elif (isinstance(image_intensity_scales, dict) is True):
            # already a dictionary
            iter_intensity_scales = image_intensity_scales
        else:
            raise ValueError("Invalid image_intensity_scales format. Please refer to the documentation for this function.")

        # We need a numpy array of the sites requested, that will be used to make sure any sites
        # that don't have data for the requested frame are not plotted. Also empty dict for images.
        site_list_arr = np.array(site_list)
        all_images = {}

        # Grab the elevation, and filling lats/lons
        elev = skymap.elevation
        polyfill_lon = skymap.polyfill_lon
        polyfill_lat = skymap.polyfill_lat

        # Now we begin to fill in the above arrays, one site at a time. Before doing so
        # we need lists to keep track of which sites actually have data for this frame.
        sites_with_data = []
        sites_with_data_idx = []

        # Determine the frame index of data the corresponds to the requested timestamp
        minimum_timestamp = (np.array(data.timestamps))[np.argmin(np.array(data.timestamps))]
        maximum_timestamp = (np.array(data.timestamps))[np.argmax(np.array(data.timestamps))]
        if timestamp < minimum_timestamp or timestamp > maximum_timestamp:
            raise ValueError("Could not create mosaic for timestamp " + timestamp.strftime("%Y/%m/%d %H:%M:%S") +
                             " as image data was only supplied for the timestamp range: " + minimum_timestamp.strftime("%Y/%m/%d %H:%M:%S") + " to " +
                             maximum_timestamp.strftime("%Y/%m/%d %H:%M:%S"))

        # Get the frame index of the timestamp closest to desired mosaic frame
        frame_idx = np.argmin(np.abs(np.array(data.timestamps) - timestamp))

        # We also define a list that will hold all unique timestamps pulled from each
        # frame's metadata. This should be of length 1, and we can check that to make
        # sure all images being plotted correspond to the same time.
        unique_timestamps = []
        n_channels_dict = {}
        for idx_for_dataype, site in enumerate(site_list):

            # set image dimensions
            height = data.images_dimensions[site][0]
            width = data.images_dimensions[site][1]

            # Grab the timestamp for this frame/site
            meta_timestamp = data.timestamps[frame_idx]

            # Determine whether current image is single or multi-channel, and add to dictionary for reference
            if len(data.images[site].shape) == 4:
                n_channels = data.images[site].shape[2]
            else:
                n_channels = 1
            n_channels_dict[site] = n_channels

            # Now, obtain the frame of interest, for this site, from the image data and flatten it
            if data.data_types[idx_for_dataype] == 'spect':
                any_spect_data = True
                rayleighs = data.images[site][:, frame_idx]
                flattened_rayleighs = np.reshape(rayleighs, height)

                tmp = flattened_rayleighs

                if (np.nansum(tmp) == 0.0):
                    # If it's sum is zero (or it is all nans), we know there is no data so we can simply continue.
                    continue

                # Scale this site's data based on previously defined scaling bounds
                tmp = scale_intensity(
                    tmp,
                    min=spect_intensity_scales[0],  # type: ignore
                    max=spect_intensity_scales[1],  # type: ignore
                    top=255,
                    memory_saver=False,
                )

            else:
                if n_channels == 1:
                    img = data.images[site][:, :, frame_idx]
                    flattened_img = np.reshape(img, (width * height))
                else:
                    img = data.images[site][:, :, :, frame_idx]
                    flattened_img = np.reshape(img, (width * height, n_channels))

                tmp = flattened_img

                if (np.nansum(tmp) == 0.0):
                    # If it's sum is zero (or it is all nans), we know there is no data so we can simply continue.
                    continue

                # Scale this site's data based on previously defined scaling bounds
                scale_site_uid = site.replace("_asi", "")
                tmp = scale_intensity(
                    tmp,
                    min=iter_intensity_scales[scale_site_uid][0],  # type: ignore
                    max=iter_intensity_scales[scale_site_uid][1],  # type: ignore
                    top=255,
                    memory_saver=False,
                )

            # Add the timestamp to tracking list if it's unique
            if meta_timestamp not in unique_timestamps:
                unique_timestamps.append(meta_timestamp)

            # Append sites to respective lists, and add image data to master list
            sites_with_data.append(site)
            sites_with_data_idx.append(np.where(site_list_arr == site)[0][0])
            all_images[site] = np.floor(tmp)

        # This checks to make sure all images have the same timestamps
        if len(unique_timestamps) != 1:
            raise AuroraXError("Error: Images have different timestamps.")

        # Create lists for tracking the pixel polygons, their values, and the order
        # that they are plotted in
        lon_list = [np.empty((0, 5))]
        lat_list = [np.empty((0, 5))]
        cmap_vals = [np.empty((0, 4))]
        plot_order = [np.empty(0, dtype=np.int64)]

        # Set up elevation increment for plotting. We start at the min elevation
        # and plot groups of elevations until reaching 90 deg.
        elev_delta = 0.1
        el = min_el
        el_bounds = [el]
        while el < 90:
            el += elev_delta
            el_bounds.append(el)
        n_el_lvls = len(el_bounds) - 1

        # Only iterate through the sites that actually have data
        for site_id, site_idx in zip(sites_with_data, sites_with_data_idx, strict=False):

            # Set the colormap based on if this is ASI or spectrograph data
            if data.data_types[site_idx] == "spect":
                site_cmap = iter_spect_cmap
            else:
                site_cmap = iter_cmap
            if spect_colormap is None:
                spect_colormap = iter_spect_cmap

            # Get this sites number of channels
            n_channels = n_channels_dict[site_id]

            # Get the elevation level that each pixel is in
            el_lvl = np.searchsorted(np.array(el_bounds, dtype=elev[site_idx].dtype), elev[site_idx], side="left") - 1

            # Get all pixels within the elevation thresholds
            el_idx = np.nonzero(np.logical_and(el_lvl >= 0, el_lvl < n_el_lvls))[0]
            if len(el_idx) == 0:
                continue

            # Grab the filling lat/lons
            el_lvl_fill_lats = polyfill_lat[site_idx][:, el_idx]
            el_lvl_fill_lons = polyfill_lon[site_idx][:, el_idx]

            # Grab the data values
            if n_channels == 1:
                el_lvl_cmap_vals = all_images[site_id][el_idx]
            else:
                el_lvl_cmap_vals = all_images[site_id][el_idx, :]

            # # Mask any nans that may have slipped through - done as a precaution
            nan_mask = ~np.isnan(el_lvl_fill_lats).any(axis=0) & ~np.isnan(el_lvl_fill_lons).any(axis=0)
            if n_channels == 1:
                nan_mask = nan_mask & ~np.isnan(el_lvl_cmap_vals)
            else:
                nan_mask = nan_mask & ~np.isnan(el_lvl_cmap_vals).any(axis=1)

            el_lvl_fill_lats = el_lvl_fill_lats[:, nan_mask]
            el_lvl_fill_lons = el_lvl_fill_lons[:, nan_mask]
            if n_channels == 1:
                el_lvl_cmap_vals = el_lvl_cmap_vals[nan_mask]
            else:
                el_lvl_cmap_vals = el_lvl_cmap_vals[nan_mask, :]

            # Convert pixel values to a normalized float
            el_lvl_colors = el_lvl_cmap_vals.astype(np.float32) / 255.0

            # Convert to RGBA colors, single channel data uses the colormap
            if n_channels == 1:
                el_lvl_colors = plt.get_cmap(site_cmap)(el_lvl_colors)
            else:
                el_lvl_colors = np.column_stack((el_lvl_colors, np.ones(len(el_lvl_colors))))

            # Pixels are plotted in order of elevation level - Always do ASI data first, as
            # spectrograph data should always be plotted last
            el_lvl = el_lvl[el_idx][nan_mask]
            if data.data_types[site_idx] == "spect":
                el_lvl = el_lvl + n_el_lvls

            # Append polygon lat/lons, values, and plotting order to master lists
            lon_list.append(el_lvl_fill_lons.T)
            lat_list.append(el_lvl_fill_lats.T)
            cmap_vals.append(el_lvl_colors)
            plot_order.append(el_lvl)

        # Sort the polygons into the order that they are plotted in
        sort_idx = np.argsort(np.concatenate(plot_order), kind="stable")
        all_lons = np.concatenate(lon_list)[sort_idx]
        all_lats = np.concatenate(lat_list)[sort_idx]
        all_cmap_vals = np.concatenate(cmap_vals)[sort_idx]

        # Use our transformer object to convert the lat/lon polygons into projection coordinates.
        lons, lats = transformer.transform(all_lons, all_lats)

        # Format polygons for creation of PolyCollection object
        lonlat_polygons = np.empty((lons.shape[0], 5, 2))
        lonlat_polygons[:, :, 0] = lons
        lonlat_polygons[:, :, 1] = lats

        # generate a PolyCollection object, containing all of the Polygons shaded with
        # their corresponding RGB value
        img_data_poly = matplotlib.collections.PolyCollection(
            lonlat_polygons,  # type: ignore
            facecolors=all_cmap_vals,
            array=None,
            # clim=[0.0, 1.0],
            edgecolors="face",
        )

        img_poly_list.append(img_data_poly)

    if isinstance(spect_colormap, list):
        spect_colormap = spect_colormap[0]

    # cast into mosaic object
    if any_spect_data:
        if len(img_poly_list) == 1:
            mosaic = Mosaic(polygon_data=img_poly_list[0],
                            cartopy_projection=cartopy_projection,
                            spect_cmap=spect_colormap,
                            spect_intensity_scale=spect_intensity_scales)  # type: ignore
        else:
            mosaic = Mosaic(polygon_data=img_poly_list,
                            cartopy_projection=cartopy_projection,
                            spect_cmap=spect_colormap,
                            spect_intensity_scale=spect_intensity_scales)  # type: ignore
    else:
        if len(img_poly_list) == 1:
            mosaic = Mosaic(polygon_data=img_poly_list[0], cartopy_projection=cartopy_projection)
        else:
            mosaic = Mosaic(polygon_data=img_poly_list, cartopy_projection=cartopy_projection)

    # return
    return mosaic
