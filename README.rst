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

Documentation
=============

The probably most extensive description of the algorithm can be found in the
abovementioned paper. In addition, we have tried to document the single parts of
the algorithm as docstrings within the code.

Installation
================

If you have a working Python environment (3.11 or newer), you can use pypi to
install the latest version.

.. code:: bash

  pip install cydets

Development
===========

To run the tests (including the docstring examples), install the package with
its development dependencies and call pytest, or tox for all Python versions
and the checks (manifest, import order):

.. code:: bash

  pip install -e ".[dev]"
  pytest
  tox

Usage
=====

The algorithm is implemented as a function which takes the values of a time
series in their order, e.g. as a list, a numpy array or a
`pandas <https://pandas.pydata.org/>`_ series.
The cycles are returned as a pandas dataframe with the positions of the start,
end and minimum of each cycle, its depth of cycle (``doc``, relative to the
range of the series) and its duration in steps.

.. code:: python

    import pandas as pd
    from cydets import detect_cycles

    # create sample data
    series = pd.Series([0, 1, 0, 0.5, 0, 1, 0, 0.5, 0, 1, 0])

    # detect cycles
    cycles = detect_cycles(series)
    #    t_start  t_end  t_minimum  doc  duration
    # 0        1      5          2  1.0         4
    # 1        3      5          4  0.5         2
    # 2        5      9          6  1.0         4
    # 3        7      9          8  0.5         2

Start, end and minimum are integer positions in the values. Only the order of
the values counts, and the index of a series is not used. The index values,
e.g. timestamps, are looked up with the positions:

.. code:: python

    starts = series.index[cycles["t_start"]]

The local minima and maxima that the cycle detection is built on are returned
as positions by ``find_local_extrema``:

.. code:: python

    from cydets import find_local_extrema

    minima, maxima = find_local_extrema(series)
    # minima: [2, 4, 6, 8], maxima: [1, 3, 5, 7, 9]

The first and last value of a series are never a local extremum. An extremum
over several equal values is reported at the last of them. The minimum of a
cycle (``t_minimum``) with such a flat valley is the first of the values,
though.

Citation
========

Please use our `entry on Zenodo <https://doi.org/10.5281/zenodo.2625698>`_ to refer a specific version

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
