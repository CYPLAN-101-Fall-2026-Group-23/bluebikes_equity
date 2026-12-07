---
title: Who Gets a Bluebike?
---

# Who Gets a Bluebike?

**Spatial and demographic equity in the Boston-area Bluebikes network, 2024**

CP 101 final project · Group 23 · George Huang, Oliver Kirk, Handson Li, Shaan Patel · [Code and data on GitHub](https://github.com/CYPLAN-101-Fall-2026-Group-23/bluebikes_equity)

**Research question:** Do Bluebikes stations and trips concentrate in higher-income neighborhoods, and who lives in the neighborhoods that use Bluebikes the least?

<!-- TODO (write-up): Introduction (why it matters, who is affected, audience, takeaway, MAUP) -->
<!-- TODO (write-up): Data Sources and Cleaning (cleaning steps with records affected, Dark Data types) -->
<!-- TODO (write-up): Methods (spatial joins: layers, join type, matches; EPSG:2249 and why; study areas) -->

## Where are the stations, and where do trips start?

<img src="visualizations/fig01_stations_by_municipality.png" alt="Map of Bluebikes stations by city or town" width="700">

**Figure 1.** Bluebikes stations in the station network, on census tracts colored by city or town.

<img src="visualizations/fig02_trips_per_station.png" alt="Maps of trips started and ended at each station" width="700">

**Figure 2.** Trips started and ended at each station in 2024: the busiest stations are in downtown Boston, Back Bay, Cambridge and along the Charles River.

## When and how far do people ride?

<img src="visualizations/fig03_trips_by_hour.png" alt="Bar chart of trips by hour of the day" width="700">

**Figure 3.** Trips started in each hour of the day in 2024.

<img src="visualizations/fig04_weekday_vs_weekend.png" alt="Trips by hour, weekdays vs. weekends" width="700">

**Figure 4.** Average trips per day in each hour: weekdays peak at the morning and evening commute, weekends in the afternoon.

<img src="visualizations/fig05_member_vs_casual.png" alt="Trips by hour, members vs. casual riders" width="700">

**Figure 5.** Trips in each hour by members and casual riders.

<img src="visualizations/fig06_trip_distance.png" alt="Bar chart of one-way trips by straight-line distance" width="700">

**Figure 6.** One-way trips by straight-line distance from the start to the end station: most rides are short.

## Who has a station nearby, and who rides?

<img src="visualizations/fig07_coverage_three_counties.png" alt="Map of trips per 1,000 residents in three counties" width="700">

**Figure 7.** Trips started per 1,000 residents in every tract of Suffolk, Middlesex and Norfolk Counties; gray tracts have no station.

<img src="visualizations/fig08_income_and_stations.png" alt="Map of median household income with stations" width="700">

**Figure 8.** Median household income by tract (quintiles), with every station on top.

<img src="visualizations/fig09_station_use_vs_income.png" alt="Scatter plot of station trips against tract income" width="700">

**Figure 9.** Each station's 2024 trips against the median household income of its tract.

<iframe src="visualizations/fig10_trips_by_month_map.html" width="100%" height="900" frameborder="0"></iframe>

**Figure 10 (interactive, animated).** Trips started per 1,000 residents, by tract and month. Press play or drag the slider to change the month; hover over a tract for details.

<iframe src="visualizations/fig11_station_income_map.html" width="100%" height="900" frameborder="0"></iframe>

**Figure 11 (interactive).** Trips started at each station, on top of tract income. Hover over a station or a tract for details.

## Do richer neighborhoods ride more?

<img src="visualizations/fig12_income_fifths_by_area.png" alt="Bar chart of trips per resident by income fifth in three study areas" width="700">

**Figure 12.** Trips per resident in each income fifth, for each study area: the answer depends on where the boundary is drawn.

## Who lives where use is lowest?

<img src="visualizations/fig13_who_lives_where_use_is_lowest.png" alt="Bar charts of race, income and stations by use third" width="700">

**Figure 13.** The tracts that have a station, split into thirds by trips per resident: who lives in each third, and how many stations each tract has on average.

## Does the result depend on the size of the units?

<img src="visualizations/fig14_scale_check.png" alt="Bar charts of stations and trips by income fifth, tracts vs. block groups" width="700">

**Figure 14.** The share of stations and trips in each income fifth, with census tracts and with the smaller block groups.

<!-- TODO (write-up): Limitations and Future Work -->
<!-- TODO (write-up): Reproducibility (link to README; run main.ipynb) -->
<!-- TODO (write-up): AI Disclosure -->
<!-- TODO (write-up): References -->
