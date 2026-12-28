======================================
CyDeTS: Cycle Detection in Time Series
======================================

.. include:: ../README.rst
    :start-after: .. docs-intro-start
    :end-before: .. docs-usage-chart

The chart shows the example series with its cycles. Each cycle is drawn as a
bracket, with a dotted line at the height of its lower border peak from its
start to its end and a solid line from there down to its minimum, which marks
the depth of the cycle. The triangles are the local extrema.

.. raw:: html
    :file: _figures/usage.html

.. include:: ../README.rst
    :start-after: .. docs-usage-chart
    :end-before: .. docs-usage-end

.. toctree::
    :maxdepth: 2
    :hidden:

    Overview <self>
    example
    api

Further pages
=============

The :doc:`example` applies CyDeTS to the day-ahead electricity price, and the
:doc:`api` documents all functions.

Links
=====

The source code and the issue tracker are on
`GitHub <https://github.com/oemof/cydets>`_, and the package is published on
`PyPI <https://pypi.org/project/cydets/>`_. To cite a specific version of
CyDeTS, please use its `entry on Zenodo <https://doi.org/10.5281/zenodo.2625698>`_.
