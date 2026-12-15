======================================
CyDeTS: Cycle Detection in Time Series
======================================

.. image:: https://github.com/oemof/cydets/workflows/tox%20pytests/badge.svg
    :target: https://github.com/oemof/cydets/actions?query=workflow%3A%22tox+pytests%22
.. image:: https://github.com/oemof/cydets/workflows/tox%20checks/badge.svg
    :target: https://github.com/oemof/cydets/actions?query=workflow%3A%22tox+checks%22
.. image:: https://github.com/oemof/cydets/workflows/packaging/badge.svg
    :target: https://github.com/oemof/cydets/actions?query=workflow%3Apackaging
.. image:: https://coveralls.io/repos/github/oemof/cydets/badge.svg?branch=master
    :target: https://coveralls.io/github/oemof/cydets?branch=master
.. image:: https://badge.fury.io/py/cydets.svg
    :target: https://badge.fury.io/py/cydets
.. image:: https://zenodo.org/badge/DOI/10.5281/zenodo.2625698.svg
   :target: https://doi.org/10.5281/zenodo.2625698

.. docs-intro-start

This package implements an algorithm to detect cycles in a times series
along with their respective depth-of-cycle (DoC) and duration.
It is maintained as a standalone package within the
`Open Energy Modelling Framework <https://oemof.org/>`_.
The acronym *CyDeTS* stands for *(Cy)cle (De)tection in (T)ime (S)eries* and
is chosen to prevent confusions with cycle definitions from graph theory.

Algorithmic results have been tested against the well known rainflow cycle counting
(RFC) method from mechanical engineering and the equivalence of both counting methods
has been proved.
The original algorithm has been developed and proposed within the following publication:

*Dambrowski, Jonny; Pichlmaier, Simon & Jossen, Andreas.
Mathematical methods for classification of state-of-charge time series for cycle lifetime prediction.
Advanced Automotive Battery Conference. Mainz, Germany. 2012.*

Thanks again to Simon Pichlmaier for sharing his code and allowing us
to port and publish the algorithm under a free license. For the original publication
please refer to Simon directly via
`Researchgate <https://www.researchgate.net/publication/310317849>`_.

Installation
============

CyDeTS needs Python 3.11 or newer and is installed from PyPI:

.. code:: bash

    pip install cydets

Usage
=====

``detect_cycles`` takes the values of a time series in their order, for
example as a list, a numpy array or a `pandas <https://pandas.pydata.org/>`_
series, and returns its cycles as a pandas dataframe:

.. code:: python

    import pandas as pd
    from cydets import detect_cycles

    series = pd.Series([0, 2, 1, 0.5, 2, 1.5, 3, 1, 0.8, 2.5, 0])
    cycles = detect_cycles(series)
    #    t_start  t_end  t_minimum       doc  duration
    # 0        1      4          3  0.500000         3
    # 1        4      6          5  0.166667         2
    # 2        6      9          8  0.566667         3

A cycle lies between two peaks, at the positions ``t_start`` and ``t_end``,
and it has its lowest value at the position ``t_minimum`` in between. Its
depth of cycle ``doc`` is the height of the lower of the two border peaks above
that minimum, relative to the range of the whole series, so that it lies
between 0 and 1. The ``duration`` of a cycle is ``t_end - t_start``, a number
of steps. Cycles can be nested, and a shallow cycle inside a deeper one is
counted as a cycle of its own.

.. docs-usage-chart

The local minima and maxima that the cycles are built from are returned as
positions by ``find_local_extrema``:

.. code:: python

    from cydets import find_local_extrema

    minima, maxima = find_local_extrema(series)
    # minima: [3, 5, 8], maxima: [1, 4, 6, 9]

All results are integer positions in the values. Only the order of the
values counts, and the index of a series is not used. The index values of a
series, for example its timestamps, are looked up with the positions:

.. code:: python

    starts = series.index[cycles["t_start"]]
    minima_times = series.index[minima]

Some details of the results:

- The first and the last value of a series are never a local extremum, but a
  cycle can start or end there.
- An extremum that spans several equal values is reported at the last of them.
  The ``t_minimum`` of a cycle with such a flat valley is the first of the
  values, though.
- Cycles with a depth of 0 are dropped, unless ``drop_zero_docs=False`` is
  passed.
- The values must be numeric and one-dimensional, without NaN. A series needs
  at least 4 values and must not be constant. A series without a peak, a
  valley or a cycle raises a ``ValueError``.

.. docs-usage-end

Documentation
=============

The documentation at https://oemof.github.io/cydets/ shows the usage example
as an interactive chart and applies CyDeTS to electricity prices.

The most extensive description of the algorithm can be found in the
publication mentioned above. In addition, the single parts of the algorithm are
documented in their docstrings.

Development
===========

To run the tests, including the examples in the docstrings, install the
package with its development dependencies and call pytest. Calling tox runs
the tests for all supported Python versions and the checks of the manifest and
the import order.

.. code:: bash

    pip install -e ".[dev]"
    pytest
    tox

Citation
========

Please use our `entry on Zenodo <https://doi.org/10.5281/zenodo.2625698>`_ to
refer to a specific version.

License
=======

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
