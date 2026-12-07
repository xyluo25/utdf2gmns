.. _quick-start-guide:

Quick start
===========

Convert the bundled Bullhead City Synchro file into GMNS CSVs. The example uses
one known intersection coordinate and can run without an online geocoding
service.

Install and open the example
----------------------------

Clone the repository and run these commands from its root. The editable install
uses the same checkout as the bundled dataset and this guide.

.. code-block:: bash

   git clone https://github.com/xyluo25/utdf2gmns.git
   cd utdf2gmns
   python -m pip install -e .

Use :doc:`Installation <_installation>` for PyPI installs, optional dependencies,
and external applications.

Geocode and export
------------------

Run this script from the repository root.

.. code-block:: python

   from utdf2gmns import UTDF2GMNS

   network = UTDF2GMNS("datasets/data_bullhead_seg4/UTDF.csv")
   network.geocode_utdf_intersections(
       single_intersection_coord={
           "INTID": "39",
           "x_coord": -114.59807666698381,
           "y_coord": 35.02605198650903,
       }
   )
   network.utdf_to_gmns(output_dir="output/gmns", incl_utdf=False)

Open ``output/gmns`` to find four network CSVs and six signal CSVs. The
:doc:`GMNS export reference <_utdf2gmns>` lists their fields, units, and file names.

.. tip::

   To convert your own file, replace the path, intersection ID, longitude, and
   latitude. To use address-based geocoding, pass ``region_name`` to
   ``UTDF2GMNS`` and call ``geocode_utdf_intersections()``. See
   :doc:`Geocoding intersections <_geocoding_intersection>`.

Run the SUMO example
--------------------

After geocoding, call ``utdf_to_sumo()`` with the same ``network`` object. Use
the :doc:`SUMO export guide <_gmns2sumo>` to install SUMO and choose a demand
mode.

.. code-block:: python

   network.utdf_to_sumo(output_dir="output/sumo", sim_name="bullhead")

Open ``output/sumo/bullhead.sumocfg`` in SUMO-GUI.

.. _visualize-the-network:

Visualize the network
---------------------

Install the visualization dependencies from the repository root.

.. code-block:: bash

   python -m pip install -e ".[base]"

Prepare the links for plotting, then choose a PNG or an interactive HTML map.

.. code-block:: python

   from utdf2gmns import plot_net_keplergl, plot_net_mpl

   network.create_gmns_links()
   plot_net_mpl(network, save_fig=True, fig_name="bullhead.png")
   plot_net_keplergl(network, save_fig=True, fig_name="bullhead.html")

.. figure:: ../_static/plot_net_keplergl_1.png
   :figclass: docs-example-figure
   :alt: Georeferenced Tempe roads and intersections displayed in Kepler.gl
   :target: https://raw.githubusercontent.com/xyluo25/utdf2gmns/17d60417d6d2eb5b196d5e7c9d0f49880e2d186f/docs/source/_static/plot_net_keplergl_1.png

   The Tempe dataset displayed with Kepler.gl.

Inspect signalized intersections
--------------------------------

Use the :doc:`Sigma-X guide <_sigma_x>` to inspect individual signalized
intersections. The workflow requires desktop Microsoft Excel on Windows or
macOS and the ``sigma-x`` package extra.

.. code-block:: python

   network.utdf_to_gmns_signal_ints()

For a closer look, the
`University Drive and Mill Avenue example <https://raw.githubusercontent.com/xyluo25/utdf2gmns/17d60417d6d2eb5b196d5e7c9d0f49880e2d186f/docs/source/_static/plot_university_mill_framework.png>`_
shows the same intersection as a street view, a GMNS map, and a SUMO network.
