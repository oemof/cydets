"""The application example: the cycles in the hourly day-ahead electricity
price in Germany in May 2025 (data: Agora Energiewende, Agorameter)."""
from pathlib import Path

import pandas as pd

from cydets import detect_cycles

DATA = Path(__file__).resolve().parent / "data" / "electricity_price_2025_05.csv"

def load():
    """The hourly price in €/MWh, indexed by the start of each hour in UTC
    (the file states the time zone; the index is plain UTC time)."""
    price = pd.read_csv(DATA, index_col="time", parse_dates=["time"])["price"]
    return price.tz_convert(None)


def cycles_of(price):
    """The cycles of the price, with their depth in €/MWh and their duration
    in hours."""
    cycles = detect_cycles(price)
    cycles["depth"] = cycles["doc"] * (price.max() - price.min())
    cycles["hours"] = cycles["duration"] / pd.Timedelta(hours=1)
    return cycles
