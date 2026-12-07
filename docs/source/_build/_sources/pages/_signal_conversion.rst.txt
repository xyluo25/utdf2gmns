.. _signal-conversation:

Signal conversion
=================

utdf2gmns reads Synchro time plans, phasing, and lane groups to associate signal
controllers with their local movements. A controller can serve multiple
intersections.

Inspect the parsed signal data
------------------------------

Call ``create_signal_control()`` on a loaded ``UTDF2GMNS`` instance. The
resulting dictionary is keyed by intersection ID.

.. code-block:: python

   from utdf2gmns import UTDF2GMNS

   network = UTDF2GMNS("datasets/data_bullhead_seg4/UTDF.csv")
   network.create_signal_control()
   print(network.network_signal_control["39"])

Export or simulate
------------------

* :doc:`GMNS export <_utdf2gmns>` writes six signal CSVs for controllers, timings,
  coordination, detectors, and phase movements.
* :doc:`SUMO export <_gmns2sumo>` applies UTDF signal timing to the generated
  SUMO network.
* :doc:`Sigma-X visualization <_sigma_x>` produces intersection-level views
  for individual signalized intersections.

.. figure:: ../_static/signal_conversation.png
   :figclass: docs-example-figure
   :alt: Diagram showing the steps of signal control conversion from Synchro to SUMO
   :target: https://raw.githubusercontent.com/xyluo25/utdf2gmns/17d60417d6d2eb5b196d5e7c9d0f49880e2d186f/docs/source/_static/signal_conversation.png

   Signal conversion workflow from
   `Integration Traffic Signal Control From Synchro to SUMO <https://www.tib-op.org/ojs/index.php/scp/article/view/1112>`_.
