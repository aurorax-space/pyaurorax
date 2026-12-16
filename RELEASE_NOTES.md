Version 1.28.0 (2026-12-13)
-------------------
- added `aurorax.tools.map_footprint_to_altitude()` to support mapping satellite footprints to the altitude of ASI data, updated footprint crib sheets
- `aurorax.tools.ccd_contour.geo()` and `mag()` now remove points that are outside of the field of view instead of placing them on its edge
- magnetic (AACGM) coordinates in `aurorax.tools` are now computed at the altitude of the data instead of at zero altitude, added `altitude_km` parameter to `add_mag_contours()` for mosaics and FoV maps
- bugfix for `aurorax.tools.ccd_contour.mag()` returning geographic contours when the altitude matched one of the skymap altitudes
- bugfix for the orientation of spectrograph FoVs
- `aurorax.tools.keogram.create_custom()` now removes points that are outside of the field of view instead of placing them on its edge
- added `aurorax.tools.calibration.trex_blue()` to support calibrating TREx Blueline data, using flatfield, Rayleighs, and dark template calibration files, added crib sheet
- added `aurorax.data.ucalgary.download_best_dark_template_calibration()`
- `aurorax.tools.calibration.rego()` and `trex_nir()` no longer clip negative values to zero in the dark frame correction
- bugfix for `aurorax.tools.calibration.rego()` and `trex_nir()` modifying the supplied images when the dark frame correction was skipped
- removed the altitude range limits in `aurorax.tools.keogram`, `ccd_contour`, and `bounding_box`, altitudes outside of the skymap altitudes are now extrapolated
- bugfix for `set_geographic_latitudes()` and `set_magnetic_latitudes()` failing for spectrograph keograms when the altitude was not one of the skymap altitudes
- bugfix for spectrograph data in mosaics being offset by half a spatial bin, skymap lats/lons are now treated as bin centers in `aurorax.tools.mosaic.prep_skymaps()`
- bugfix for `aurorax.tools.mosaic.create()` failing when a site had no data for the requested timestamp, that site (and any nan pixels) are now left out
- bugfix for `aurorax.tools.mosaic.prep_images()` failing when the first site only had one frame
- bugfix for `aurorax.tools.mosaic.create()` failing when spectrograph data was listed before imager data from the same site
- performance improvements for `aurorax.tools.mosaic.prep_skymaps()`, `aurorax.tools.mosaic.create()`, and plotting mosaics
- added `markersize` parameter to `add_geo_contours()` and `add_mag_contours()` for mosaics
- bugfix for `aurorax.tools.mosaic.create()` failing with lists of prepped data when `image_intensity_scales` was not a dictionary
- bugfix for plotting a mosaic with `rayleighs=True` failing when `cbar_colormap` was not supplied, it now defaults to `gray`
- bugfix for mosaics with only spectrograph data not getting the default spectrograph colormap and colorbar
- performance improvements for `aurorax.tools.scale_intensity()` when `min` and `max` are supplied
- dropped support for Python 3.10, Python 3.11+ is now required


Version 1.27.1 (2026-11-19)
-------------------
- ATM documentation update


Version 1.27.0 (2026-10-14)
-------------------
- added `aurorax.tools.geocentric_to_geodetic()` to support converting geocentric spacecraft locations and footprints to geodetic
- updated `Location` and `EphemerisData` docstrings to state
  - spacecraft ephemeris location values are geocentric, retrieved from SSCWeb
  - `nbtrace`/`sbtrace` are the field-line footprints traced to 100 km
  - `location_geo` is the sub-satellite point
- updated crib sheets that plot satellite footprints 
  - `plot_satellite_footprint_on_ccd_image` and `mosaic_with_satellite_location_data` now plot the `nbtrace` footprint converted to geodetic instead of the `location_geo` sub-satellite point
  - note that these updates change the plotted location of spacecrafts by ~20km


Version 1.26.0 (2026-09-23)
-------------------
- ATM changes
  - forward: `maxwellian_energy_flux` now defaults to 0; at least one energy flux or a `custom_spectrum` is required
  - forward: added `maxwellian_mean_energy` as an alternative to `maxwellian_characteristic_energy` (at most one may be given)
  - inverse: `precipitation_flux_spectral_type` is now required (previously defaulted to `gaussian`)
  - client-side PyUCalgarySRS errors are now raised as `AuroraXError`
  - updated the ATM crib sheets, including the inverse-to-forward example, which previously passed the mean energy as the characteristic energy
  - removed the outdated ATM model version 1.0 note from the forward crib sheet
- pyucalgarysrs dependency bump


Version 1.25.0 (2026-09-21)
-------------------
- updated machine learning metadata filter examples and tests to use the new v2 THEMIS ASI model keys (`ucalgary_themis_apa_ml_v2` and `ucalgary_themis_cloud_ml_v2`, and their `_confidence` counterparts)
- updated all documentation links to the new AuroraX documentation site, as docs.aurorax.space has been retired in favour of https://aurorax.space/docs
- moved the `subminute_precision` parameter ahead of `response_format` in the `aurorax.search.conjunctions.search()` signature, grouping it with the other search criteria parameters
- removed the legacy example scripts for conjunction, ephemeris, and data product searching
- test suite updates


Version 1.24.0 (2026-09-09)
-------------------
- added `subminute_precision` parameter to conjunction searching, enabling conjunctions at sub-minute precision instead of the default one-minute precision
  - added the parameter to the `aurorax.search.conjunctions.search()` function and the `ConjunctionSearch` class
  - added the field to the CLI conjunction search template
  - added backwards compatibility for deprecated `epoch_search_precision` field
- updated conjunction searching examples notebook, including a new example of searching with sub-minute precision
- test suite updates


Version 1.23.0 (2026-09-08)
-------------------
- added `--api-timeout` option to the CLI for setting the API request timeout
- multiprocessing in `tools.movie()` and `tools.mosaic.prep_skymaps()` now uses the `forkserver` start method where available, adopting the Python 3.14 default
- test suite updates


Version 1.22.2 (2026-08-21)
-------------------
- Bugfix for contour color validation rejecting valid matplotlib colors


Version 1.22.1 (2026-07-22)
-------------------
- TREx Spectrograph bugfix for metadata parsing


Version 1.22.0 (2026-01-31)
-------------------
- ATM model changes
  - removed support for use of ATM model version 1.0. To use this version of the model, please use a previous version of this library.
  - forward function
    - renamed `height_integrated_rayleighs_lbh` output flag to `height_integrated_rayleighs_smile_uvi_lbh`
    - renamed `emission_lbh` output flag to `emission_smile_uvi_lbh`
    - renamed `plasma_pederson_conductivity` output flag to `plasma_pedersen_conductivity`
  - inversion function
    - removed the `atmospheric_attenuation_correction` parameter (was deprecated in v1.18.0)
- updated crib sheets
- test suite updates
- bump PyUCalgarySRS dependency to latest


Version 1.21.1 (2026-01-31)
-------------------
- bugfix for skymap altitude extrapolation above top precalculated value
- updated crib sheets
- adjust PyUCalgarySRS dependency limits


Version 1.21.0 (2025-12-10)
-------------------
- removed support for Python 3.9


Version 1.20.0 (2025-09-11)
-------------------
- updates for ATM inversion routine
  - changed `characteristic_energy` output flag and data to `mean_energy`.
  - added `special_logic_keyword` parameter to help handle specific non-standard use cases on the backend ATM API.
- bump PyUCalgarySRS dependency to latest


Version 1.19.0 (2025-07-02)
-------------------
- enabled TREx ATM model version 2.0 by default for inversion calculation
- updated crib sheets for ATM
- bump PyUCalgarySRS dependency to latest


Version 1.18.0 (2025-06-23)
-------------------
- added support for SMILE ASI data
- added ability to create field-of-view (FoV) maps for any instrument network
- added support for TREx ATM model version 2.0; enabled by default for 'forward' calculation function, will enable by default for inversion in near-future release
- added `Keogram.inject_nans()` function to allow for dynamic handling of missing data
- added `percentile` parameter for custom keogram function
- created several additional crib sheets
- bugfix for TREx Spectrograph geo/mag coordinates in keograms
- bugfix for movie generation
- updated test suite to include tests for all the latest analysis support functions, coverage now at ~100% (see COVERAGE.md for full details)
- updated numpy dependency version range
- bump PyUCalgarySRS dependency to latest


Version 1.17.0 (2025-05-14)
-------------------
- bugfix for `DataSource` object's `pretty_print()` function
- adjustments to data download path initialization logic
- bump PyUCalgarySRS dependency to latest


Version 1.16.1 (2025-05-05)
-------------------
- relaxed `termcolor` dependency versions


Version 1.16.0 (2025-04-15)
-------------------
- added `inject_nans()` function to `Keogram` object, updated example notebooks to show usage
- added example for TREx RGB 'burst' data mosaic generation
- added geo/mag coordinate compatibility for TREx Spectrograph keogram generation, updated example notebook
- adjustments to ATM inverse documentation and example


Version 1.15.0 (2025-02-12)
-------------------
- updates for serialization of data when `response_format` parameter is used for conjunction/ephemeris/data product searching
- default changed to `True` for the `create_response_format_template()` helper functions
- example notebooks for conjunction/ephemeris/data product updated to include example of using the response format parameter


Version 1.14.0 (2025-02-11)
-------------------
- added support for NumPy 2.0+
- updated dependency ranges to add more flexibility


Version 1.13.0 (2025-02-10)
-------------------
- major updates to test suite
- bugfixes
  - issue when changing matplotlib theme back to 'default'
  - CLI `sources get --format` bugfix for full record format
  - improve handling of conjunction/ephemeris/data product searches that return no results when retrieving data
  - improve handling of conjunction/ephemeris/data product searches which receive incorrect criteria blocks
  - issue when ordering by 'owner' for `aurorax.search.sources.list()` and `aurorax.search.sources.search()` functions
  - incorrect typing for `aurorax.search.data_products.search()` function's `data_product_type` parameter (corrected to be list of literals, instead of single literal)
- removed `aurorax-cli search sources get_stats` command (`aurorax-cli search sources get --include-stats` flag covers this functionality)
- removed `aurorax-cli search util ground_to_nbtrace` and `aurorax-cli search util ground_to_sbtrace` commands (use library functions instead)
- removed setter class for `api_headers` and `srs_obj` in `PyAurorax()` objects
- changed the `distance` parameter for `aurorax.search.conjunctions.create_advanced_distance_combos()` function to be optional, defaulting to None
- added the `aurorax.search.conjunctions.create_response_format_template()` function to assist with specifying the `response_format` parameter to a conjunction search
- changed `aurorax.search.conjunctions.swarmaurora.open_in_browser()` function to raise a ValueError instead of a AuroraXError when the 'browser' parameter was an unsupport choice
- changed `MetadataFilter` and `MetadataFilterExpression` classes to raise ValueError instead of AuroraXError when an unsupported operator was specified
- bump PyUCalgarySRS dependency to latest


Version 1.12.0 (2025-01-27)
-------------------
- updates to conjunction, ephemeris, and data product searching in the `aurorax.search` module
  - added support for custom lat/lon searching (#81)
  - added new criteria block classes to help with searching: `GroundCriteriaBlock`, `SpaceCriteriaBlock`, `EventCriteriaBlock`, and `CustomLocationsCriteriaBlock` (#54, #51)
  - added new `MetadataFilter` and `MetadataFilterExpression` classes to help with searching (#28)
  - removed `epoch_search_precision` field for conjunction searching
  - added `describe()` function to all search objects
  - added ability to do conjunction searches using a dictionary or string, updated examples notebook (#76)
- added `limit` parameter to `aurorax.search.sources.list_in_table()` function
- added `aurorax.search.conjunctions.create_advanced_distance_combos()` helper function for complex conjunction searches
- updates to crib sheets to show how to use updated conjunction, ephemeris, and data products search functions
- type hinting updates
- bump PyUCalgarySRS dependency to latest


Version 1.11.0 (2025-01-23)
-------------------
- updates to docstrings
- added `title` parameter to montage `create()` function
- bump PyUCalgarySRS dependency to latest


Version 1.10.0 (2025-01-21)
-------------------
- refactor `tools` modules to be integrated with `PyAuroraX()` object
- added `progress_bar_backend` parameter to `PyAuroraX()` object
- bump PyUCalgarySRS dependency to latest


Version 1.9.0 (2025-01-20)
-------------------
- bump PyUCalgarySRS dependency to latest


Version 1.8.0 (2024-12-29)
-------------------
- bump PyUCalgarySRS dependency to latest
- added `pretty_print()` functions to all `at.tools` classes
- added level filtering for dataset listing functions


Version 1.7.0 (2024-12-14)
-------------------
- added `pretty_print()` functions to several classes: `DataSource`, `DataSourceStatistics`, `ConjunctionSearch`, `DataProductSearch`, `EphemerisSearch`


Version 1.6.0 (2024-12-10)
-------------------
- added dataset_name optional parameter to the `purge_download_output_root_path()` function


Version 1.5.0 (2024-12-07)
-------------------
- added support for downloading, reading, and analysis of the TREx Spectrograph data
- added support for `start_time` and `end_time` parameters to all read functions
- added `get_dataset()` function for retrieving a specific single dataset


Version 1.4.0 (2024-11-29)
-------------------
- updates for filtering datasets specifically supported by this library


Version 1.3.3 (2024-11-27)
-------------------
- pinned PyUCalgarySRS dependency


Version 1.3.2 (2024-10-29)
--------------------
- bugfix to `scale_intensity()` function to handle scaling a single RGB image


Version 1.3.1 (2024-07-09)
--------------------
- increase PyUCalgarySRS dependency version


Version 1.3.0 (2024-07-09)
--------------------
- adjustment to ATM `forward()` function `timescale_transport` default value. Changed from 5 minutes to 10 minutes.


Version 1.2.0 (2024-07-09)
--------------------
- addition of `prep_grid_image()` function for turning grid data to RGBA for plotting
- added examples for plotting various gridded data


Version 1.1.0 (2024-06-26)
--------------------
- increase PyUCalgarySRS dependency version to support new grid file datasets


Version 1.0.2 (2024-06-25)
--------------------
- bugfix for search engine `get_data` calls where an extra slash in the URL was causing errors


Version 1.0.1 (2024-06-24)
--------------------
- bugfix for TREx RGB mosaic scaling
- added ATM inverse `atmospheric_attenuation_correction` flag
- forced PyUCalgarySRS version 1.0.8 or higher to support the above two fixes


Version 1.0.0 (2024-06-23)
--------------------
Please note that this release contains major breaking changes.

- Major codebase refactor. All functions are now accessed via a PyAuroraX object which must be instantiated. This was done in support of the new submodules.
- Addition of submodules: 
  - `data` for data downloading and reading
  - `models` for using the TREx Auroral Transport Model (ATM)
  - `tools` for All-sky Imager analysis support tools
- Naming convention for exceptions changed. AuroraXException is now AuroraXError ('Exception' changed to 'Error'), adhering to best practices for naming Python exceptions.
- Removed `sources.get_stats()` function. This was deprecated within the AuroraX API, and replaced by `include_stats` flags part of the other data source listing/get functions.
functionality.
- API `authenticate()` function removed. Not necessary anymore due to the refactor.
- Class renames
    - `Ephemeris` renamed to `EphemerisData`
    - `DataProduct` renamed to `DataProductData`
    - Ephemeris `Search` renamed to `EphemerisSearch`
    - Conjunction `Search` renamed to `ConjunctionSearch`
    - Data product `Search` renamed to `DataProductSearch`
- CLI commands previously available are now wrapped into a `search` top level command (ie. `aurorax-cli sources list` is now `aurorax-cli search sources list`)
- Other
  - Add chunking of ephemeris data upload (#80)
  - Collapse data source partial_update function into single update function (#33)
  - Add exception handling for when API is in maintenance mode (#77)
  - Add ability to upload ephemeris records with null location data (#78)
  - Updates to adding data sources (#79)


Version 0.13.3 (2023-06-20)
--------------------
Bugfix for `pyaurorax.Location` class validator


Version 0.13.2 (2023-02-25)
--------------------
Updated data source retrieval to handle new adhoc sources


Version 0.13.1 (2023-02-15)
--------------------
Minor bugfix for Ephemeris class output string


Version 0.13.0 (2022-11-08)
--------------------
Additional error handling for search requests.


Version 0.12.0 (2022-11-02)
--------------------
- Add search request listing to CLI program (#65)
- Remove search_async functions (#49)
- Remove data sources 'partial_update' function (#64)
- Add support for Python 3.10 (#40)


Version 0.11.0 (2022-10-22)
--------------------
Dropped support for Python 3.6 and added support for Python 3.10. Updated various dependency versions.


Version 0.10.0 (2022-07-25)
--------------------
- Add functions for interacting with Swarm-Aurora using conjunction searches (#73)
- Remove default conjunction types of only nbtrace (#72)
- Add functions for getting the request URL (#74)


Version 0.9.2 (2022-02-11)
--------------------
- Final updates for 0.9.0 release (#69)
- Switch data products delete and delete_daterange functions (#68)
- Add aurorax-cli command line application (#30)
- Stack trace when requesting status for a request ID that doesn't exist bug (#67)
- Add error handling for missing data file in get_data requests function (#66)
- Add data source search function (#62)
- More updates for v0.9.0 release (#61)
- Update Jupyter notebooks and standalone tests to sync up with latest codebase (#32)
- Change __repr__ methods to be object format instead of pformatted dicts (#60)
- Make printing of data source object respond to the format parameter (#59)
- Majority of updates for v0.9.0 release (#58)
- Add describe utility functions (#27)
- Simplify the data source get functions (#34)
- Add events to the searches as another criteria block (#50)
- Change max_distances to advanced_distances for conjunction search (#55)
- Make advanced_distances not rely on the default distance (#56)
- Add a set of 'data product type' variables (#52)
- Add metadata filter capabilities to conjunction searches invalid (#53)
- Add a set of 'conjunction type' variables (#47)
- Merge search_async into search function (#48)
- Add a set of 'source_type' variables (#46)
- Add a set of 'format' variables (#43)
- Make aacgmv2 an optional dependency (#45)
- Clean up output from mypy tests (#31)
- Add optional type to functions that need it (#29)
- Reorganize codebase to split into more files (#35)
- Change default data source format to "full_record" (#36)
- Change flake8 dependency into a dev dependency (#37)
- Upgrade dependencies for 0.9.0 release (#38)
- Add MacOS and Windows tests to the CI pipeline (#39)


Version 0.8.0 or earlier (2020-06-13 to 2021-12-30)
--------------------
Active development. Changes not documented.
