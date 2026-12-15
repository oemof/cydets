"""Tests for cycle detection package."""
from datetime import datetime

import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from cydets.algorithm import detect_cycles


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
