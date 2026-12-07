Installation
============

utdf2gmns supports Python 3.10 through 3.13.

Install from PyPI
-----------------

.. code-block:: bash

   python -m pip install utdf2gmns

The default install provides the Python dependencies for geocoding and GMNS
export. See the :doc:`quickstart <quick_start>` for a conversion with the bundled
dataset.

Install from a checkout
-----------------------

Run this command from the repository root to use the source version.

.. code-block:: bash

   python -m pip install -e .

Add an extra
------------

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - Extra
     - Install from PyPI
     - Use it for
   * - ``base``
     - ``python -m pip install "utdf2gmns[base]"``
     - Matplotlib plots, interactive Kepler.gl maps, and the extended data stack
   * - ``sigma-x``
     - ``python -m pip install "utdf2gmns[sigma-x]"``
     - Signalized intersection visualizations on Windows or macOS with desktop Excel
   * - ``test``
     - ``python -m pip install "utdf2gmns[test]"``
     - Unit tests and documentation tools
   * - ``all``
     - ``python -m pip install "utdf2gmns[all]"``
     - All extras supported on your platform

For an editable install with an extra, use a command such as
``python -m pip install -e ".[base]"``. The ``base`` extra applies the Setuptools
version required by Kepler.gl.

Build the documentation locally
-------------------------------

Run these commands from the repository root to use the Read the Docs
requirements and write the HTML to ``docs/source/_build/html``.

.. code-block:: bash

   python -m pip install -r docs/source/requirements.txt
   python -m sphinx -b html docs/source docs/source/_build/html

External applications
---------------------

* **SUMO** requires a local SUMO installation and ``netconvert`` on your
  ``PATH``. See :doc:`SUMO export <_gmns2sumo>`.
* **Sigma-X** requires desktop Microsoft Excel on Windows or macOS. See
  :doc:`Sigma-X visualization <_sigma_x>`.
