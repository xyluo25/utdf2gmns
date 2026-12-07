.. _gmns-to-sumo-format:

SUMO export
===========

Build a SUMO simulation from a geocoded Synchro UTDF network. The converter
generates SUMO nodes, edges, connections, routes, and a configuration file.

.. important::

   Install `SUMO <https://sumo.dlr.de/docs/Installing/index.html>`_ and add its
   ``bin`` directory to your system ``PATH`` so the converter can run ``netconvert``.

Create the simulation
---------------------

Use the geocoded ``network`` object from the :doc:`quickstart <quick_start>`.

.. code-block:: python

   network.utdf_to_sumo(output_dir="output/sumo", sim_name="bullhead")

Open the generated configuration in SUMO-GUI.

.. code-block:: bash

   sumo-gui -c output/sumo/bullhead.sumocfg

With the default options, the files go into an ``utdf_to_sumo`` folder beside
the source UTDF file and use the prefix ``utdf_to_sumo``.

Choose the demand mode
----------------------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Option
     - Behavior
   * - ``flow_mode="network"``
     - Default. Builds network-level vehicle routes from UTDF turning counts.
   * - ``flow_mode="intersection"``
     - Builds intersection-level flows and uses a SUMO router to create routes.

Set ``remove_loop_detectors=False`` to create the additional-files XML for loop
detectors. Use ``sim_duration`` in seconds to change the simulation length.

.. figure:: ../_static/plot_university_mill_sumo.png
   :figclass: docs-example-figure
   :alt: University Drive and Mill Avenue intersection represented in SUMO
   :target: https://raw.githubusercontent.com/xyluo25/utdf2gmns/17d60417d6d2eb5b196d5e7c9d0f49880e2d186f/docs/source/_static/plot_university_mill_sumo.png

   The University Drive and Mill Avenue example in SUMO.
