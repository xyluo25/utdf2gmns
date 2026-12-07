utdf2gmns
=========

.. container:: docs-hero

   .. container:: docs-hero-copy

      .. rubric:: Convert Synchro UTDF to GMNS and SUMO

      Turn a Synchro traffic network into georeferenced road, lane, movement, and
      signal tables. Prepare a SUMO simulation from the same input.

      .. container:: docs-actions

         :doc:`Run the quickstart <pages/quick_start>`
         :doc:`Browse GMNS outputs <pages/_utdf2gmns>`

   .. figure:: _static/plot_net_keplergl_1.png
      :figclass: docs-hero-map
      :alt: Tempe road network with yellow links and red nodes on a dark basemap
      :target: https://raw.githubusercontent.com/xyluo25/utdf2gmns/17d60417d6d2eb5b196d5e7c9d0f49880e2d186f/docs/source/_static/plot_net_keplergl_1.png

      Tempe, Arizona, viewed in Kepler.gl.

.. container:: docs-install

   .. rubric:: Install from PyPI

   .. code-block:: bash

      python -m pip install utdf2gmns

   Python 3.10–3.13 · :doc:`Installation options <pages/_installation>`

Choose an output
----------------

.. container:: docs-card-grid

   .. container:: docs-card

      .. rubric:: GMNS network

      Export node, link, lane, movement, and signal CSVs for GIS and traffic analysis.

      :doc:`GMNS table reference <pages/_utdf2gmns>`

   .. container:: docs-card

      .. rubric:: SUMO simulation

      Build a simulation network, apply signal timing, and generate vehicle demand.

      :doc:`SUMO export guide <pages/_gmns2sumo>`

   .. container:: docs-card

      .. rubric:: Network visualization

      Inspect the network with a static plot or an interactive map.

      :ref:`Map and plot examples <visualize-the-network>`

.. toctree::
   :caption: Getting started
   :hidden:
   :maxdepth: 2

   Installation <pages/_installation>
   Quick start <pages/quick_start>
   Prepare a UTDF file <pages/_read_utdf>
   Geocode intersections <pages/_geocoding_intersection>

.. toctree::
   :caption: Conversion
   :hidden:
   :maxdepth: 2

   GMNS export <pages/_utdf2gmns>
   SUMO export <pages/_gmns2sumo>
   Signal conversion <pages/_signal_conversion>
   Sigma-X visualization <pages/_sigma_x>

.. toctree::
   :caption: Reference
   :hidden:
   :maxdepth: 2

   API reference <pages/api_reference>
   Citation and support <pages/support>

Project resources
-----------------

`GitHub <https://github.com/xyluo25/utdf2gmns>`_ ·
`PyPI <https://pypi.org/project/utdf2gmns/>`_ ·
`Archived v1.2.6 release <https://doi.org/10.5281/zenodo.23817796>`_ ·
:doc:`Citation and support <pages/support>`

Early development took place at `ASU Trans-AI-LAB <https://github.com/asu-trans-ai-lab/utdf2gmns>`_.
