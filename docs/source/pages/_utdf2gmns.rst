===================
UTDF To GMNS Format
===================

Convert UTDF files to GMNS format.
This script converts UTDF files to GMNS format. It reads the UTDF file, extracts the relevant data, and writes it to GMNS format files.
The resulting GMNS files are saved in an ``utdf_to_gmns`` folder beside the input by default.

    - node.csv

    - link.csv

    - lane.csv

    - movement.csv

    - signals.json and signal.json (identical per-intersection signal data)

    - signal_controller.csv

    - signal_coordination.csv

    - signal_detector.csv

    - signal_phase_mvmt.csv

    - signal_timing_plan.csv

    - signal_timing_phase.csv

    - utdf_nodes.csv

    - utdf_links.csv

    - utdf_lanes.csv

    - utdf_network.csv

    - utdf_phases.csv

    - utdf_timeplans.csv

The four network tables contain all official GMNS columns followed by extension
columns. Unavailable optional values are blank. Every table includes its headers
even when it has no rows. Coordinates are longitude and latitude. ``length`` is
in kilometers, ``free_speed`` is in kilometers per hour, and ``z_coord`` and
``width`` are in meters. ``length_m`` and ``free_speed_mps`` retain the original
length and speed extensions.

Lane numbers increase from left to right. The leftmost through lane is 1, and
dedicated left-turn and U-turn lanes use negative numbers. ``sumo_lane_index``
retains each lane's right-to-left SUMO index. The movement lane bounds use GMNS
lane numbers when the lanes form a contiguous range. The extension index lists
retain all movement lane indices. ``lanes`` counts permanent lanes, and
``total_lanes`` includes added turn pockets.

The `GMNS signal tables <https://zephyr-data-specs.github.io/GMNS/#signals>`_
use seconds for timings and meters for detector distances. The timing snapshot is
exported as one all-day plan per controller. Detector lanes use the lane numbers
in ``lane.csv``. Tables are written with headers even when no rows are available.

GMNS Link Generation
====================
There are two ways to generate GMNS links from UTDF files:

1. **Create Link Line**

   - This method creates a link line from the UTDF file. It uses the coordinates of the nodes in the UTDF file to create a line that represents the link.
   - The resulting link line is saved in the GMNS format.

2. **Create Link Polygon**

   - This method creates a link polygon from the UTDF file. It uses the coordinates of the nodes and number of lanes in each link to create a polygon that represents the link (`With multiple lanes for each direction`).

Create Link Line
~~~~~~~~~~~~~~~~

.. code-block:: python
    :linenos:
    :emphasize-lines: 13

    import utdf2gmns as ug

    if __name__ == "__main__":

        region_name = " Bullhead City, AZ"
        path_utdf = "datasets/data_bullhead_seg4/UTDF.csv"

        net = ug.UTDF2GMNS(utdf_filename=path_utdf, region_name=region_name, verbose=False)

        single_coord = {"INTID": "39", "x_coord": -114.59807666698381, "y_coord": 35.02605198650903}
        net.geocode_utdf_intersections(single_intersection_coord=single_coord)

        net.create_gmns_links(is_link_polygon=False)

Create Link Polygon
~~~~~~~~~~~~~~~~~~~
.. code-block:: python
    :linenos:
    :emphasize-lines: 13

    import utdf2gmns as ug

    if __name__ == "__main__":

        region_name = " Bullhead City, AZ"
        path_utdf = "datasets/data_bullhead_seg4/UTDF.csv"

        net = ug.UTDF2GMNS(utdf_filename=path_utdf, region_name=region_name, verbose=False)

        single_coord = {"INTID": "39", "x_coord": -114.59807666698381, "y_coord": 35.02605198650903}
        net.geocode_utdf_intersections(single_intersection_coord=single_coord)

        net.create_gmns_links(is_link_polygon=True)

UTDF To GMNS
============
.. code-block:: python
    :linenos:
    :emphasize-lines: 15

    import utdf2gmns as ug

    if __name__ == "__main__":

        region_name = " Bullhead City, AZ"
        path_utdf = "datasets/data_bullhead_seg4/UTDF.csv"

        net = ug.UTDF2GMNS(utdf_filename=path_utdf, region_name=region_name, verbose=False)

        single_coord = {"INTID": "39", "x_coord": -114.59807666698381, "y_coord": 35.02605198650903}
        net.geocode_utdf_intersections(single_intersection_coord=single_coord)

        net.create_gmns_links(is_link_polygon=False)

        net.utdf_to_gmns(incl_utdf=True)

The resulting GMNS network can be opened in QGIS, ArcGIS or any other GIS software that supports GMNS format (Below: example nodes and links).

.. image:: ../_static/gmns_node_link.png
    :width: 600px
    :alt: GMNS node link
