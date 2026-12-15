"""Tests for cycle detection package."""
from datetime import datetime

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
        ([0, 1, 0], ValueError),  # too short
        ([0, 1, 2, 3, 2, 1, 0], ValueError),  # no cycle
    ],
    ids=["no_peak", "no_valley", "nones", "too_short", "no_cycle"],
)
def test_errors(values, error):
    """Wrong input raises a meaningful error."""
    with pytest.raises(error):
        detect_cycles(pd.Series(values))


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


def test_integer_index_matches_default_index():
    """With a default RangeIndex, integer_index gives the same cycles."""
    series = pd.Series([0, 2, 1, 0.5, 2, 2, 3, 1, 1, 2.5, 0])
    assert_frame_equal(detect_cycles(series), detect_cycles(series, integer_index=True), check_dtype=False)


def test_datetime_index():
    """A DatetimeIndex gives timestamps for start, end and minimum and a
    timedelta as duration."""
    values = [0, 1, 0, -1, 0, 1, 0, -1, 0, 1, 0]
    index = pd.date_range(start="2019-01-01", freq="1D", periods=len(values))
    cycles = detect_cycles(pd.Series(values, index=index))
    t0, t1, t2 = (datetime(2019, 1, d) for d in (2, 6, 10))
    tmin1, tmin2 = datetime(2019, 1, 4), datetime(2019, 1, 8)
    expected = pd.DataFrame(
        [[t0, t1, tmin1, 1.0, t1 - t0], [t1, t2, tmin2, 1.0, t2 - t1]],
        columns=["t_start", "t_end", "t_minimum", "doc", "duration"],
    )
    assert_frame_equal(cycles, expected, check_dtype=False)


def test_local_extrema():
    """Valleys and peaks on an integer index."""
    minima, maxima = find_local_extrema(pd.Series([0, 1, 0, -1, 0, 1, 0, -1, 0, 1, 0]))
    assert minima.tolist() == [3, 7]
    assert maxima.tolist() == [1, 5, 9]


def test_local_extrema_in_the_index_of_the_cycles():
    """With a DatetimeIndex the extrema are timestamps like the cycles: every
    cycle's minimum is a local minimum, every start and end inside the
    series a local maximum. With integer_index both are positions."""
    values = [0, 2, 1, 0.5, 2, 1.5, 3, 1, 0.8, 2.5, 0]  # no plateau: see test_local_extrema_on_a_plateau
    series = pd.Series(values, index=pd.date_range(start="2019-01-01", freq="1D", periods=len(values)))
    for integer_index in (False, True):
        cycles = detect_cycles(series, integer_index=integer_index)
        minima, maxima = find_local_extrema(series, integer_index=integer_index)
        assert set(cycles["t_minimum"]) <= set(minima)
        first, last = (0, len(series) - 1) if integer_index else (series.index[0], series.index[-1])
        borders = set(cycles["t_start"]) | set(cycles["t_end"])
        assert borders - {first, last} <= set(maxima)
    minima, maxima = find_local_extrema(series)
    assert isinstance(minima, pd.DatetimeIndex) and isinstance(maxima, pd.DatetimeIndex)
    assert minima.tolist() == [pd.Timestamp("2019-01-04"), pd.Timestamp("2019-01-06"), pd.Timestamp("2019-01-09")]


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
    [([0, 1, 0], ValueError), ([2, 2, 2, 2], ValueError), ([None, None, None, None], TypeError)],
    ids=["too_short", "constant", "nones"],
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
