Example: electricity prices
===========================

The cycles of the wholesale electricity price show how the price rises and
falls and on which time scales it does so. Each cycle is a valley between two
peaks, and its depth is the spread between the price at the valley and the
price at the lower of the two peaks. A storage that charges in the valley and
discharges at the peak could earn at most that spread per MWh, before losses.

The data is the hourly day-ahead price for Germany in May 2025 in €/MWh, taken
from the Agorameter of Agora Energiewende [#agorameter]_. The file
``docs/data/electricity_price_2025_05.csv`` holds the price column of the
Agorameter export for the 744 hours of May in UTC, converted from German
summer time (UTC+2). ``load`` reads the file into a pandas series indexed by
the time of each hour:

.. literalinclude:: prices.py
    :pyobject: load

``cycles_of`` passes the price to CyDeTS and adds what the charts below need.
CyDeTS returns the start, end and minimum of each cycle as positions in the
series, and the index of the series gives their times. The duration of a
cycle in hours is the time between its start and its end, and its depth in
€/MWh is the depth of cycle ``doc`` multiplied by the range of the price:

.. literalinclude:: prices.py
    :pyobject: cycles_of

The two functions together give the table that all charts on this page are
drawn from:

.. code:: python

    price = load()
    cycles = cycles_of(price)
    cycles[["start", "end", "minimum", "hours", "depth"]].head().round({"depth": 1})

.. literalinclude:: _figures/price_cycles.txt
    :language: none

The price and its cycles
------------------------

Within a day the price typically has two peaks, one in the morning and one in
the evening, with a valley at midday in between. In May the price at midday
was below zero on average. These short cycles lie inside daily cycles, which in
turn lie inside cycles that last several days or weeks.

.. raw:: html
    :file: _figures/price_timeline.html

Depth and duration
------------------

The first chart shows the duration and the depth of each cycle in May. The
two histograms below it show how the cycles are distributed over their depth
and over their duration.

.. raw:: html
    :file: _figures/price_scatter.html

.. raw:: html
    :file: _figures/price_depths.html

.. raw:: html
    :file: _figures/price_durations.html

.. rubric:: Notes

.. [#agorameter] Agora Energiewende (2026): Agorameter. Version 4.1.4, Berlin, 07.07.2026. Accessed on 15.12.2026.
