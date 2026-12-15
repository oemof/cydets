Changelog
=========

2.0 (unreleased)
----------------

Breaking changes
~~~~~~~~~~~~~~~~

- ``detect_cycles`` returns the start, end and minimum of the cycles as
  integer positions in the values, and the duration as a number of steps.
  Before, they were given in the index of the input series by default. The
  index values, e.g. timestamps, are looked up with the positions:
  ``series.index[cycles["t_start"]]``. This also fixes cycle times that lost
  their time zone, which for an index in a time zone other than UTC gave
  wrong times.
- The ``integer_index`` option of ``detect_cycles`` is removed, as the results
  are always positions. Passing it raises a ``TypeError``.
- The first argument is now named ``values`` instead of ``series``.
- Python 3.11 or newer, numpy 1.26 or newer and pandas 2.2.2 or newer are
  required.

New features
~~~~~~~~~~~~

- ``detect_cycles`` accepts any one-dimensional sequence of numbers, e.g. a
  list or a numpy array, besides a pandas series.
- ``find_local_extrema`` returns the positions of the local minima and maxima
  that the cycle detection is built on.
- Clear errors for values that are not numeric, not one-dimensional or contain
  NaN.

Other changes
~~~~~~~~~~~~~

- Packaging with flit and a ``pyproject.toml``, tests with pytest, and
  continuous integration on GitHub Actions.
- The license is stated as MIT in the package metadata, as in the license
  file.
