"""Tests for cycle detection package."""
import numpy as np
import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from cydets.algorithm import detect_cycles
from cydets.algorithm import find_local_extrema


@pytest.mark.parametrize(
    "values, error",
    [
        ([0, 0, 0, 0], ValueError),  # no peak
        ([0, 1, 0, -1], ValueError),  # no valley
        ([None, None, None, None], TypeError),
        (["a", "b", "a", "b"], TypeError),  # not numeric
        ([0, 1, 0], ValueError),  # too short
        ([0, 1, 2, 3, 2, 1, 0], ValueError),  # no cycle
        ([0, 1, np.nan, 1, 0, 1, 0], ValueError),
        ([[0, 1, 0, 1], [1, 0, 1, 0]], ValueError),  # two-dimensional
    ],
    ids=["no_peak", "no_valley", "nones", "strings", "too_short", "no_cycle", "nan", "2d"],
)
def test_errors(values, error):
    """Wrong input raises a meaningful error."""
    with pytest.raises(error):
        detect_cycles(values)


@pytest.mark.parametrize(
    "values, expected",
    [
        ([0, 1, 0, -1, 0, 1, 0, -1, 0, 1, 0], 40),
        ([0, 1, 0, 0.5, 0, 1, 0, 0.5, 0, 1, 0], 79),
        ([0, 2, 1, 0.5, 2, 2, 3, 1, 1, 2.5, 0], 41),
    ],
    ids=["2xlong", "2xlong1xshort", "mixed"],
)
def test_examples(values, expected):
    """Sum over all columns of the cycles found (kind of checksum)."""
    cycles = detect_cycles(pd.Series(values))
    assert cycles.sum().sum() == expected, cycles


VALUES = [0, 2, 1, 0.5, 2, 1.5, 3, 1, 0.8, 2.5, 0]  # no plateau: see test_local_extrema_on_a_plateau


@pytest.mark.parametrize("kind", ["series", "numpy", "list", "tuple"])
def test_any_sequence_gives_the_same_positions(kind):
    """A list, a tuple, a numpy array and a series give the same cycles, as
    integer positions."""
    values = {"series": pd.Series(VALUES), "numpy": np.array(VALUES), "list": VALUES, "tuple": tuple(VALUES)}[kind]
    cycles = detect_cycles(values)
    expected = pd.DataFrame({"t_start": [1, 4, 6], "t_end": [4, 6, 9], "t_minimum": [3, 5, 8],
                             "doc": [0.5, 1 / 6, 0.8 / 1.5 + 0.1 / 3], "duration": [3, 2, 3]})
    assert_frame_equal(cycles, expected)
    assert [x.tolist() for x in find_local_extrema(values)] == [[3, 5, 8], [1, 4, 6, 9]]


@pytest.mark.parametrize("kind", ["list", "numpy int", "numpy float32", "numpy float64"])
def test_arrays_and_lists_match_the_series(kind):
    """On a longer series with ties and plateaus (whole numbers, so every
    type holds them exactly), a list and numpy arrays of several dtypes give
    what the series gives, and the input is left as it was."""
    walk = np.cumsum(np.random.default_rng(1).integers(-2, 3, 500))
    values = {"list": walk.tolist(), "numpy int": walk.copy(), "numpy float32": walk.astype(np.float32),
              "numpy float64": walk.astype(float)}[kind]
    before = np.array(values, copy=True)
    assert_frame_equal(detect_cycles(values), detect_cycles(pd.Series(walk)))
    for got, expected in zip(find_local_extrema(values), find_local_extrema(pd.Series(walk))):
        np.testing.assert_array_equal(got, expected)
    np.testing.assert_array_equal(np.asarray(values), before)


@pytest.mark.parametrize(
    "index",
    [
        pd.RangeIndex(100, 111),
        pd.Index([5, 3, 9, 1, 0, 7, 2, 8, 6, 4, 10]),  # unsorted
        pd.Index(list("abcdefghijk")),
        pd.Index([0, 1, 1, 2, 3, 4, 5, 6, 7, 8, 9]),  # duplicate labels
        pd.date_range("2025-01-01", periods=11, freq="h", tz="Europe/Berlin"),
        pd.period_range("2025-01-01", periods=11, freq="h"),
    ],
    ids=["offset", "unsorted", "strings", "duplicates", "timezone", "periods"],
)
def test_the_index_of_a_series_is_not_used(index):
    """Only the order of the values counts: any index gives the positions of
    a plain list."""
    series = pd.Series(VALUES, index=index)
    assert_frame_equal(detect_cycles(series), detect_cycles(VALUES))
    assert [x.tolist() for x in find_local_extrema(series)] == [x.tolist() for x in find_local_extrema(VALUES)]


def test_positions_give_the_index_values():
    """The positions look up the index of a series, keeping its time zone."""
    index = pd.date_range("2025-01-01", periods=len(VALUES), freq="h", tz="Europe/Berlin")
    series = pd.Series(VALUES, index=index)
    cycles = detect_cycles(series)
    starts = series.index[cycles["t_start"]]
    assert starts.tz is not None and str(starts.tz) == "Europe/Berlin"
    assert starts.tolist() == [index[1], index[4], index[6]]
    minima, _ = find_local_extrema(series)
    assert series.index[minima].tolist() == [index[3], index[5], index[8]]


def test_integer_index_was_removed():
    """Passing integer_index explains that results are positions now."""
    for function in (detect_cycles, find_local_extrema):
        with pytest.raises(TypeError, match="removed in cydets 2.0"):
            function(VALUES, integer_index=True)


def test_local_extrema():
    """Valleys and peaks on an integer index."""
    minima, maxima = find_local_extrema(pd.Series([0, 1, 0, -1, 0, 1, 0, -1, 0, 1, 0]))
    assert minima.tolist() == [3, 7]
    assert maxima.tolist() == [1, 5, 9]


def test_local_extrema_match_the_cycles():
    """Every cycle's minimum is a local minimum, every start and end inside
    the series a local maximum."""
    cycles = detect_cycles(VALUES)
    minima, maxima = find_local_extrema(VALUES)
    assert set(cycles["t_minimum"]) <= set(minima)
    borders = set(cycles["t_start"]) | set(cycles["t_end"])
    assert borders - {0, len(VALUES) - 1} <= set(maxima)


def test_local_extrema_leave_out_the_ends():
    """The first and last value have a neighbour on one side only."""
    minima, maxima = find_local_extrema(pd.Series([3, 0, 2, 0, 3]))
    assert minima.tolist() == [1, 3]
    assert maxima.tolist() == [2]


def test_local_extrema_on_a_plateau():
    """An extremum over several equal values is reported at the last one."""
    minima, maxima = find_local_extrema(pd.Series([0, 2, 2, 0, 1, 0, 0, 2]))
    assert maxima.tolist() == [2, 4]
    assert minima.tolist() == [3, 6]


def test_local_extrema_do_not_depend_on_offset_and_scale():
    """The series is normalized first: shifting and scaling it changes nothing."""
    series = pd.Series([0, 2, 1, 0.5, 2, 2, 3, 1, 1, 2.5, 0])
    expected = [index.tolist() for index in find_local_extrema(series)]
    assert [index.tolist() for index in find_local_extrema(100 + 7 * series)] == expected
    assert [index.tolist() for index in find_local_extrema(series - 50)] == expected


@pytest.mark.parametrize(
    "values, error",
    [([0, 1, 0], ValueError), ([2, 2, 2, 2], ValueError), ([None, None, None, None], TypeError),
     ([0, 1, np.nan, 1, 0], ValueError)],
    ids=["too_short", "constant", "nones", "nan"],
)
def test_local_extrema_errors(values, error):
    """The input is checked as for the cycle detection."""
    with pytest.raises(error):
        find_local_extrema(pd.Series(values))


def test_detect_cycles_returns_the_cycles_only():
    """The extrema are not an option of detect_cycles."""
    with pytest.raises(TypeError):
        detect_cycles(pd.Series([0, 1, 0, -1, 0, 1, 0]), local_extrema=True)


def test_flat_valley_minimum_is_its_first_value():
    """On a flat valley the cycle's minimum is the first of the equal values,
    the local minimum the last (documented in both functions)."""
    series = pd.Series([0, 2, 1, 1, 2, 0])
    assert detect_cycles(series)["t_minimum"].tolist() == [2]
    assert find_local_extrema(series)[0].tolist() == [3]
