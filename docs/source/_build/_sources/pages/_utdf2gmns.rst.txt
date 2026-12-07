.. _utdf-to-gmns-format:

GMNS export
===========

``UTDF2GMNS.utdf_to_gmns()`` exports the geocoded network and its signal data.
Follow the :doc:`quickstart <quick_start>` to generate a sample.

.. code-block:: python

   network.utdf_to_gmns(
       output_dir="output/gmns",
       incl_utdf=False,
   )

The default output folder is ``utdf_to_gmns`` beside the UTDF file. The four
network tables put official GMNS fields first, followed by the extension fields.
Unavailable optional values are blank. Each table includes its headers even
when it has no rows. `GMNS network schemas <https://zephyr-data-specs.github.io/GMNS/#specification-tables>`_

Network tables
--------------

.. list-table::
   :header-rows: 1
   :class: docs-file-table
   :widths: 34 66

   * - File
     - Contents
   * - ``node.csv``
     - Georeferenced intersections and the nodes at turn-bay boundaries
   * - ``link.csv``
     - Directed road links, geometry, speeds, and lane counts
   * - ``lane.csv``
     - Individual lanes and their GMNS numbers, SUMO indices, and geometry
   * - ``movement.csv``
     - Turning movements and turn-bay connections with inbound and outbound lane references

Coordinates are longitude and latitude. Link ``length`` uses kilometers and
``free_speed`` uses kilometers per hour. Lane width and node elevation use
meters. The extra fields ``length_m`` and ``free_speed_mps`` retain the values
in meters and meters per second.

Lane numbers increase from left to right. The leftmost through lane is 1, and
dedicated left-turn and U-turn lanes use negative numbers. The ``sumo_lane_index``
field keeps the original right-to-left index. Movement lane bounds use GMNS
numbers for contiguous groups, and the extension lists retain all lane indices.
Link ``lanes`` counts permanent lanes, and ``total_lanes`` includes added turn
pockets.

.. figure:: ../_static/gmns_node_link.png
   :figclass: docs-example-figure
   :alt: Exported GMNS nodes and links overlaid on a street map
   :target: https://raw.githubusercontent.com/xyluo25/utdf2gmns/17d60417d6d2eb5b196d5e7c9d0f49880e2d186f/docs/source/_static/gmns_node_link.png

   GMNS node and link geometries from the sample network.

Signal tables
-------------

.. list-table::
   :header-rows: 1
   :class: docs-file-table
   :widths: 48 52

   * - File
     - Contents
   * - ``signal_controller.csv``
     - Controller IDs, including controllers shared across intersections
   * - ``signal_timing_plan.csv``
     - Timing plans and cycle lengths
   * - ``signal_timing_phase.csv``
     - Phase timings, rings, barriers, and positions
   * - ``signal_phase_mvmt.csv``
     - Phase assignments for protected, permitted, and right-turn-on-red movements
   * - ``signal_coordination.csv``
     - Coordination references and offsets where available
   * - ``signal_detector.csv``
     - Detector locations and lane references where available

The combined UTDF snapshot becomes one all-day plan per controller. Timing
values use seconds. Detector distances use meters, and detector lanes refer to
the exported ``lane_num`` values. `GMNS signal schemas <https://zephyr-data-specs.github.io/GMNS/#signals>`_

Source tables
-------------

Set ``incl_utdf=True`` to include the parsed UTDF data in the same folder. This
is the default.

* ``utdf_network.csv`` and ``utdf_nodes.csv``
* ``utdf_links.csv`` and ``utdf_lanes.csv``
* ``utdf_timeplans.csv`` and ``utdf_phases.csv``
