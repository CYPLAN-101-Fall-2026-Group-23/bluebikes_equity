---
title: Who Gets a Bluebike?
---

# Who Gets a Bluebike?

**Spatial and demographic equity in the Boston-area Bluebikes network, 2024**

CP 101 final project · Group 23 · George Huang, Oliver Kirk, Handson Li, Shaan Patel · [Code and data on GitHub](https://github.com/CYPLAN-101-Fall-2026-Group-23/bluebikes_equity)

**Research question:** Do lower-income neighborhoods in the Boston area have less walking access to Bluebikes stations, and who lives in the neighborhoods that use Bluebikes the least?

## Introduction

Bikeshare is supposed to be a cheap, flexible way to get around. It only helps the people who have a station near them, though. If stations and rides pile up in wealthier neighborhoods, the system mostly serves people who already have the most transportation options. Lower-income residents and residents of color would get less out of it.

We look at Bluebikes, the bikeshare system in Boston and nearby cities, using every trip from 2024. We ask two questions. First, do lower-income neighborhoods have less walking access to a station? Second, who lives in the neighborhoods that use Bluebikes the least? This should be useful to city transportation planners and to anyone deciding where new stations go.

We define the key terms up front. A **neighborhood** is a census tract. A **lower-income neighborhood** is a tract in the lowest fifth (quintile) of median household income within the study area. In our main study area that means $21,250 to $72,411. **Walking access** is the share of a group's residents who live within a quarter mile (1,320 feet) of a station, which is about a 5-minute walk. We sharpened the question to focus on walking access after feedback on our presentation, because "access" was too vague and a station only helps people who can walk to it.

Our short answer: no. Lower-income neighborhoods have the best walking access, not the worst. In the area Bluebikes serves, 85.6% of residents in the lowest-income fifth live within a quarter mile of a station, compared with 68.4% in the highest-income fifth. That holds at an eighth of a mile and at half a mile too. The bigger gaps are elsewhere. First, 70.7% of residents in Suffolk, Middlesex and Norfolk Counties live in a tract with no station at all. Second, the tracts where most residents are Black or Hispanic have the fewest stations per person and the lowest use, at about the same incomes as busier areas. Third, use rises steeply with the share of households that don't own a car. We also show that the answer to income questions changes depending on where you draw the study area. That is the modifiable areal unit problem (MAUP), and we come back to it in Figures 8 and 9.

## Data sources and cleaning

We use three data sources:

* **Bluebikes trip data, 2024.** Twelve monthly files from [Bluebikes System Data](https://bluebikes.com/system-data), with 4,751,790 trips. Each trip has a start and end station, start and end times, and whether the rider is a member or a casual rider. There is nothing about the rider's age, income, race or home.
* **American Community Survey (ACS) 2020–2024 5-year estimates,** from Census Reporter. For every census tract in the three counties we use median household income (B19013), population (B01003), race and ethnicity (B03002) and households with no vehicle (B08201). For the scale check we also use income and population for every block group.
* **Census cartographic boundary files, 2023,** for tract and place (city or town) boundaries in Massachusetts.

We cleaned the trips with five rules, applied one at a time. Each rule's count is saved in `data/processed/cleaning_log.csv`.

| Rule | Trips removed | Why |
|---|---:|---|
| No start station | 1,435 | We count trips by where they start, so these can't be placed on the map. |
| Shorter than 1 minute | 17,473 | Bluebikes left these out of its exports starting in June 2024. Removing them from every month keeps January to May comparable with June to December. |
| Longer than 24 hours | 3,702 | These are almost always lost or unreturned bikes, not rides. |
| Started outside 2024 | 0 | Kept as a check in case the study period changes. |
| Duplicate across months | 123 | Rides that crossed midnight on May 31 show up in both the May and June files. |

In total we removed 22,733 trips, or 0.48%, leaving 4,729,057. We kept the roughly 0.1% of trips that have a start station but no end station, because every count in this project is based on where a trip starts. We considered dropping only trips under 1 minute that started and ended at the same station, which is the usual "false start" rule. We didn't, because the bigger problem was that Bluebikes changed its export in June, and only a rule applied to every month fixes that.

### Missing data

Missing data is small in count but not random, so we describe each case with David Hand's *Dark Data* types.

* **Tracts with no income estimate (DD-Type 1: Data We Know Are Missing).** The Census left median income blank for 23 of 746 tracts in the three counties, and for 2 of the 299 tracts in our main study area. Those 2 tracts hold 7,228 people, 0.7% of the study area. They also have very heavy Bluebikes use: 93,086 trips, 2.0% of all trips in the area. The Census usually leaves income blank when too few households were surveyed, which often happens in tracts full of college students. If these tracts are low-income, leaving them out makes the lowest-income fifth look like it rides a little less than it really does. We kept these tracts on every map, colored gray as "no estimate," and only left them out of the income comparisons. We chose this over estimating their income from neighboring tracts, because that would invent numbers in exactly the places the Census said it could not measure.
* **Top-coded incomes (DD-Type 9: Summaries of Data).** The ACS reports any median above $250,000 as $250,001. Six tracts in our main study area hit that cap, and 154 block groups do. This only affects the highest income fifth, and only by squashing its top end, so it doesn't change which group a tract falls into.
* **Who the riders are (DD-Type 5: Missing What Matters).** The trip data never says who rode. A trip that starts in a tract could be by someone who lives there, works there or is visiting. This is the biggest gap in the data, and it is why we describe neighborhoods, not riders.
* **Sampling error in census estimates (DD-Type 10: Measurement Error and Uncertainty).** ACS numbers are survey estimates. For block groups, the median margin of error on income is 37% of the estimate, which is why tracts are our main unit.
* **Short trips that vanish in June (DD-Type 7: Changes with Time).** This is the export change behind cleaning rule 2.

## Methods

**Spatial unit.** Our main unit is the census tract (about 3,600 people each in our study area). It is the smallest unit where ACS income estimates are reasonably reliable. We considered block groups (about 1,200 people each), but their income estimates have a median margin of error of 37%, so we use them only for population in the walking-access measure and as a check (Figure 9). We considered cities and towns, but there are only 12 in the network, which is far too coarse to see differences inside Boston.

**Coordinate system.** Every spatial step uses EPSG:2249, NAD83 / Massachusetts Mainland, in US survey feet. It is the Massachusetts version of the EPSG:2227 we used for Berkeley in class. It measures in feet, so distances and areas are real lengths.

**Spatial joins.**

1. Stations to tracts: a left join of station points to tract polygons with the `within` predicate. 509 of the 529 stations are in the three counties, and all 509 matched a tract. The other 20 are outside our area (18 in Salem, one in Hingham, and one on the shoreline just past the simplified boundary).
2. Tracts to cities and towns: a join of each tract's center point to place polygons, which gives us the City of Boston study area.
3. Stations to block groups: the same kind of join as step 1. 485 stations fall in a block group inside the main study area.

**Study areas.** We use three, and every result says which one:

* **Station network (main):** the 299 residential tracts that have a station or are surrounded by tracts that do, with 1,088,514 people. This is the area Bluebikes actually serves.
* **City of Boston:** 190 residential tracts.
* **Three counties:** all 724 residential tracts in Suffolk, Middlesex and Norfolk Counties.

A tract counts as residential if at least 500 people live there. The rest are parks, the airport and islands, where a per-resident rate doesn't mean anything.

**Measures.** Use is trips started per 1,000 residents. When we compare income groups, we divide the group's total trips by its total residents. We don't average the tract rates, because they are extremely skewed: a few downtown tracts pass 8,000 trips per 1,000 residents, mostly from commuters. An average would let those few tracts drive the result.

**Classification.** Every income and use group uses quantiles, made with `mapclassify` in `analysis/classify.py`. Quantiles put the same number of tracts in each group, so "the lowest-income fifth" means exactly that, and each map color covers a fifth of neighborhoods. We considered equal intervals, but income and use are both skewed, so most tracts would land in the bottom class. We considered Jenks natural breaks, but the breaks would change from map to map and study area to study area, which makes comparing them harder.

**Walking access.** We measure access two ways. The simple way is whether a tract has a station (Figure 2). The main way (Figures 3 to 5) has four steps:

1. Draw a quarter-mile (1,320-foot) buffer around every station and merge them into one shape. Because EPSG:2249 is in feet, the buffer distance is a real length.
2. For each block group, find the share of its area inside that shape.
3. Multiply that share by the block group's population. A block group with 1,000 residents that is 40% inside the shape counts as 400 people within walking distance.
4. Add up the people within walking distance in each income fifth of tracts and divide by everyone in that fifth.

We use block groups for population because they are about a third the size of tracts, so the estimate of who is inside the buffer is sharper. We still group by tract income, because block group incomes are too noisy. A quarter mile is a common planning rule of thumb for walking to transit, but it is still a choice. So Figure 5 repeats the measure at an eighth of a mile (660 feet) and half a mile (2,640 feet). A better version would measure walking distance along streets, for example with `osmnx`, and use where homes actually are. That is future work.

## Where are the stations?

Figure 1 shows how far the network reaches.

<img src="visualizations/fig01_stations_by_municipality.png" alt="Map of 509 Bluebikes stations as orange dots, with Boston, Cambridge and Somerville shaded and the 9 other cities and towns in gray" width="700">

**Figure 1.** Bluebikes stations in the station network, 2024, with the three cities that have the most stations shaded and the other 9 cities and towns in gray. Sources: Bluebikes, U.S. Census Bureau. We use a map because the question is about where stations are, and we shade only three cities so the colors stay readable for color-blind viewers.

The network has 509 stations across 12 cities and towns, but 416 of them (82%) are in Boston (281), Cambridge (91) and Somerville (44). The other 9 cities and towns share 93. Stations get much thinner toward the edges, which matters for everything that follows. A tract on the edge can have one station that most of its residents can't easily walk to.

Most rides are short. 68% of the 4,557,834 one-way trips are under 1.5 miles (Figure A2), and the busiest hour starts at 17:00, with a weekday commuting shape (Figure A1). So a station mainly helps people who live or work close to it. That is why our first question is about walking access.

## Do lower-income neighborhoods have less walking access?

<img src="visualizations/fig02_coverage_three_counties.png" alt="Map of trips per 1,000 residents in every tract of three counties, with most outer tracts gray for no station" width="700">

**Figure 2.** Trips started per 1,000 residents in every residential tract of Suffolk, Middlesex and Norfolk Counties, 2024. Gray tracts have no station. Classes are quantiles. Sources: Bluebikes, U.S. Census Bureau ACS 2020–2024. We show all three counties to make the coverage gap visible.

This is the largest gap we found. 70.7% of residents in the three counties live in a tract with no Bluebikes station. Inside the station network, that share is only 15.3%. So the first question isn't who rides more, it's who can reach a station at all. Most of the gray tracts are suburbs, not lower-income neighborhoods.

<img src="visualizations/fig03_walking_access_map.png" alt="Map of median household income by tract in five blue quintiles, with orange outlines around the area within a quarter mile of a station and orange station dots" width="700">

**Figure 3.** Median household income by tract in quintiles, with the edge of the area within a quarter mile of a station outlined in orange, station network, 2024. Sources: Bluebikes, ACS 2020–2024. A map shows where the gaps are, which a bar chart can't. We outline the walking area instead of filling it so the income colors stay readable.

The lightest, lowest-income tracts, mostly in Boston, Chelsea and Everett, sit mostly inside the orange outlines. The biggest areas outside them are dark, high-income tracts at the edge of the network. Newton alone has 5.5 square miles of high-income tracts more than a quarter mile from a station, and Medford has 2.8.

<img src="visualizations/fig04_walking_access_by_income.png" alt="Grouped bar chart of the share of residents within a quarter mile of a station by income fifth for three study areas, highest in the lowest-income fifth" width="700">

**Figure 4.** Share of residents within a quarter mile of a Bluebikes station, by income fifth of tracts, for each study area, 2024. Residents are estimated from block group populations, weighted by the share of each block group's area inside the quarter-mile buffers. Sources: Bluebikes, ACS 2020–2024 (B01003, B19013). Grouped bars let you compare the same income group across study areas.

This is the main answer to our first question. In every study area, the lowest-income fifth has the best walking access:

* **Station network:** 85.6% of residents in the lowest-income fifth live within a quarter mile of a station, compared with 68.4% in the highest-income fifth. Overall it is 77.8%.
* **City of Boston:** 83.6% in the lowest fifth, compared with 77.2% in the highest. The middle fifths are lowest here, at about 70%.
* **Three counties:** 56.6% in the lowest fifth, compared with only 15.5% in the highest.

One reason is density. Lower-income tracts in the network are about twice as dense, with 21,700 people per square mile in the lowest fifth and 10,500 in the highest. So each station has more people living within a short walk. That doesn't make the result wrong. It means stations are placed where people are packed in, and in this region those places are lower-income. The caveat is that we assume people are spread evenly inside each block group.

<img src="visualizations/fig05_walking_distance_check.png" alt="Grouped bar chart of the share of residents within an eighth, a quarter and a half mile of a station by income fifth, with the lowest-income fifth highest at every distance" width="700">

**Figure 5.** Share of residents within an eighth, a quarter and a half mile of a station, by income fifth, station network, 2024. Same method and sources as Figure 4. Lighter to darker blue means a longer walk.

The quarter mile is our choice, so we checked whether a different distance changes the answer. It doesn't. The lowest-income fifth leads at every distance: 41.3% compared with 29.5% at an eighth of a mile, 85.6% compared with 68.4% at a quarter mile, and 99.7% compared with 91.2% at half a mile. At half a mile almost everyone in the network is covered, so the gap shrinks to 8.5 points. Follow-up question: does walking distance along real streets, around rivers and highways, tell the same story?

## Do lower-income neighborhoods ride less?

Access is not the same as use, so we also check where trips start. A scatter plot of each station's trips against its tract's income shows no clear trend (Figure A3 in the appendix).

<iframe src="visualizations/fig06_trips_by_month_map.html" title="Interactive map of trips per 1,000 residents by tract, with a month slider" width="100%" height="900" frameborder="0"></iframe>

**Figure 6 (interactive).** Trips started per 1,000 residents by tract and month, station network, 2024. Drag the slider to change the month and hover over a tract for details. Quantile classes, with zero trips shown separately in gray. Sources: Bluebikes, ACS 2020–2024. An interactive map lets you see both place and season, which would take 12 static maps.

Use rises from about 161,000 trips in January to about 567,000 in September, then falls again. The same tracts stay busiest all year, though. Outer tracts drop to zero in winter more often. Follow-up question: is winter use lower for weather alone, or do some areas lose service in winter?

<iframe src="visualizations/fig07_station_income_map.html" title="Interactive map of Bluebikes stations sized by 2024 trips, over tract median household income" width="100%" height="900" frameborder="0"></iframe>

**Figure 7 (interactive).** Trips started at each station in 2024, on top of tract median household income in quintiles, station network. Drag the two ends of the slider to show a range of income groups, from 1 (lowest fifth) to 5 (highest fifth). Group 0 is tracts with no income estimate and stations in tracts with no residents, like parks and the airport. The slider filters tracts and stations together, using lonboard's DataFilterExtension. Hover over a station or tract for details. Sources: Bluebikes, ACS 2020–2024. An interactive map lets readers pull out one income group at a time and check any station's trips, which a static map can't do.

Big, busy orange circles appear in both light blue (lower-income) and dark blue (higher-income) tracts, which matches Figure A3. Setting the slider to group 1 alone shows 94 stations in the lowest-income fifth, about the same as the 93 in the highest-income fifth. The busiest stations are in downtown Boston, Back Bay, Cambridge and along the Charles River. These are job and university centers, so many of these trips probably start where people work or study, not where they live. Follow-up question: how much of each tract's use comes from residents, and how much from commuters?

<img src="visualizations/fig08_income_fifths_by_area.png" alt="Grouped bar chart of trips per resident by income fifth for three study areas" width="700">

**Figure 8.** Trips started per resident in each income fifth, for each of the three study areas, 2024. Income fifths are quantiles of tracts within each study area. Sources: Bluebikes, ACS 2020–2024. Grouped bars match Figure 4, so access and use can be compared directly.

The answer depends on where the boundary is drawn:

* **Station network:** no clear income trend. The lowest-income fifth takes 4.50 trips per resident and the highest takes 3.91. The highest is the fourth fifth at 5.13.
* **City of Boston:** the highest-income fifth rides the most by far, at 6.21 trips per resident, three times the second-lowest fifth at 2.10. So inside the city, wealthier neighborhoods ride more even though they don't have better walking access (Figure 4).
* **Three counties:** the lowest-income fifth rides the most at 2.69, because the dense, lower-income urban core has stations and the wealthier suburbs mostly don't. It holds 30.1% of stations and only 13.8% are in the highest-income fifth.

This is the MAUP in action. The same trips and the same tracts give three different answers depending on the study area. So any claim about income has to say which area it is about. Follow-up question: inside Boston, is the high use in the top fifth driven by residents or by job centers in those tracts?

<img src="visualizations/fig09_scale_check.png" alt="Two grouped bar charts comparing each income fifth's share of stations and trips at tract and block group level" width="700">

**Figure 9.** Each income fifth's share of stations and trips, with census tracts and with the smaller block groups, station network, 2024. The dashed line is 20%, an even split. Sources: Bluebikes, ACS 2020–2024 tract and block group estimates.

Our tract results hold at the smaller scale. The lowest-income fifth has 19.1% of stations with tracts and 19.6% with block groups, and 22.3% of trips with tracts and 20.5% with block groups. No group's share of trips moves by more than 1.8 percentage points. So changing the unit size matters much less than changing the study area (Figure 8). One caveat: block group incomes are noisy, with a median margin of error of 37%.

## Who lives where use is lowest?

<img src="visualizations/fig10_who_lives_where_use_is_lowest.png" alt="Three bar charts comparing the least used, middle and most used thirds of tracts on race, income and stations per tract" width="700">

**Figure 10.** The 242 tracts with a station, split into thirds by trips per resident: the share of residents who are Black or Hispanic, median household income, and average stations per tract, station network, 2024. Sources: Bluebikes, ACS 2020–2024. Splitting into thirds makes the comparison simple to read.

The least-used third is very different from the most-used third:

* 43.1% of residents are Black or Hispanic, compared with 18.6% in the most-used third.
* It has 1.41 stations per tract, compared with 2.95.
* 19.3% of households have no car, compared with 42.6%.
* Median incomes are close: $109,100 compared with $120,875.

So the tracts that use Bluebikes least are not mainly poorer. They have more Black and Hispanic residents, fewer stations and more car ownership. These are neighborhood averages, so they don't mean Black or Hispanic residents ride less as individuals. That would be the ecological fallacy. Follow-up question: would adding stations in these tracts raise use, or are there other barriers, like cost, safety or bike lanes?

<img src="visualizations/fig11_use_by_race_and_car_free.png" alt="Three bar charts: trips per resident and stations per 10,000 residents are both lowest in the fifth of tracts with the highest share of Black or Hispanic residents, and trips per resident rise from 1.09 to 10.47 with the share of households with no vehicle" width="900">

**Figure 11.** The 299 tracts in the station network, split into fifths two ways, 2024. Left and middle: trips per resident and stations per 10,000 residents, by the share of residents who are Black or Hispanic. Right: trips per resident, by the share of households with no vehicle. Sources: Bluebikes, ACS 2020–2024 (B03002, B08201). Putting the panels side by side shows that station density moves with use, and that car ownership tracks use more closely than race does.

The fifth of tracts where 52% to 94% of residents are Black or Hispanic has the lowest use of any group, at 0.79 trips per resident, and the fewest stations, at 2.72 per 10,000 residents. The middle fifth (15% to 24% Black or Hispanic) has 8.78 trips per resident and 7.04 stations per 10,000. That is 11 times the use and 2.6 times the stations. The pattern isn't a straight line, though. The fifth with the lowest share of Black or Hispanic residents also rides less (2.73), likely because many of those tracts are on the car-oriented edge of the network. This backs up Figure 10 using all 299 tracts. These are neighborhood patterns. They don't tell us how often individual Black or Hispanic residents ride, which would be the ecological fallacy. Follow-up question: is low use in these neighborhoods mostly about fewer stations, or also about cost, safety and bike lanes?

Use climbs steadily with car-free households, from 1.09 trips per resident where 1% to 15% of households have no car, to 10.47 where 46% to 81% have none. That is almost 10 times as much. Car ownership tracks use far more closely than income does in Figure 8. It probably also stands in for density, since car-free households cluster near downtown, where stations and jobs are. So this is a correlation, not proof that not owning a car causes people to ride. Follow-up question: would the gap shrink if we controlled for population density?

## Conclusion

Do lower-income neighborhoods have less walking access to Bluebikes? No. In every study area, the lowest-income fifth of tracts has the highest share of residents within a quarter mile of a station. In the area Bluebikes serves, that is 85.6% against 68.4% for the highest-income fifth (Figure 4). The result holds at an eighth of a mile and at half a mile (Figure 5), and it holds partly because lower-income tracts are about twice as dense. The real access gap is coverage across the region: 70.7% of residents in the three counties have no station in their tract, and those are mostly wealthier suburbs (Figure 2). Access also doesn't guarantee use. Inside the City of Boston, the highest-income fifth rides the most even though it doesn't have the best access (Figure 8).

Who lives where use is lowest? Neighborhoods with more Black and Hispanic residents, fewer stations and more car owners, at about the same income as busier areas (Figures 10 and 11). Where most residents are Black or Hispanic, use is 0.79 trips per resident, the lowest of any group. Car ownership tracks use more closely than anything else we measured (Figure 11). So the bigger divides are station density, race and car ownership, not income. All of these findings apply to 2024 and to these three counties. They describe neighborhoods, not individual riders, and they are correlations, not causes.

## Limitations and future work

* **Walking access is approximate.** Figures 3 to 5 use straight-line buffers, which ignore rivers, highways and the street grid, and assume people are spread evenly inside each block group.
* **Density.** Lower-income tracts are denser, so more people fit inside each buffer. Our measure counts people, which is what matters for equity, but it does not tell us whether stations are spread evenly over land area.
* **Trips measure use, not access.** Trips started in a tract count everyone who rides from there, not just residents. Downtown tracts look busy partly because people who work there ride from them.
* **Student tracts.** Tracts near universities show low household incomes and heavy use, because students have low household incomes. Income is a rough measure of need there.
* **Neighborhoods, not riders.** We never know who the rider is, so we can't say anything about individuals (the ecological fallacy).
* **The study area changes the answer (MAUP).** See Figure 8.
* **Different years.** Census estimates cover 2020–2024, boundaries are from 2023 and trips are from 2024. All use 2020 census tracts, so they line up.
* **Future work:** measure walking distance along streets with `osmnx`, control for population density when comparing car ownership and use, add bike lane data, and test whether new stations raised use where they opened.

## Reproducibility

Everything runs from one notebook, `main.ipynb`, in about 15 seconds with no edits. The [README](https://github.com/CYPLAN-101-Fall-2026-Group-23/bluebikes_equity#readme) explains how to install the packages in `requirements.txt`, run the project, and rebuild the trip tables from the raw Bluebikes files.

## AI disclosure

We used Claude (Anthropic), an AI assistant, during this project. It helped us draft code for the walking-access map and checks (Figures 3 to 5), the interactive maps (Figures 6 and 7), the scale check (Figure 9), the race and car-ownership analysis (Figure 11) and some helper functions in `analysis/`, troubleshoot git and GitHub Pages, and draft parts of this write-up, which we then edited and checked against our results. Every team member reviewed the code and can explain each step. **[Edit this paragraph so it matches exactly how your group used AI.]**

## References

* Bluebikes. *System Data.* https://bluebikes.com/system-data
* U.S. Census Bureau. *American Community Survey 2020–2024 5-year estimates,* tables B19013, B01003, B03002 and B08201 for tracts, and B19013 and B01003 for block groups, accessed through Census Reporter, https://censusreporter.org
* U.S. Census Bureau. *Cartographic Boundary Files, 2023.* https://www.census.gov/geographies/mapping-files/time-series/geo/cartographic-boundary.html
* Hand, D. J. (2020). *Dark Data: Why What You Don't Know Matters.* Princeton University Press.
* Openshaw, S. (1984). *The Modifiable Areal Unit Problem.* Concepts and Techniques in Modern Geography 38. Geo Books.
* Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. *American Sociological Review,* 15(3), 351–357.

## Appendix: supporting figures

These figures give context for the main results. They are not needed to answer the research question, so we keep them here.

<img src="visualizations/figA1_trips_by_hour.png" alt="Two back-to-back bar charts of trips by hour: weekdays peak at 8:00 and 17:00 while weekends peak in the afternoon, and members follow the commuting peaks more than casual riders" width="900">

**Figure A1.** Trips started in each hour of the day, station network, 2024. Left: average trips per day, weekdays vs. weekends. Right: all trips, members vs. casual riders. Source: Bluebikes. Back-to-back bars let you compare two groups hour by hour on the same clock. The left panel shows averages per day, not totals, because 2024 had 262 weekdays and only 104 weekend days. Totals would make weekdays look about 2.5 times busier just because there are more of them.

Across all 4,713,961 trips, the busiest hour starts at 17:00, and there is a second peak in the morning. The left panel shows that this commuting shape comes from weekdays. Weekends rise slowly to an afternoon peak. That suggests Bluebikes works as transportation and not just recreation. In the right panel, members take 71% of all trips, and their trips follow the commuting peaks. Casual riders take 29%, and a bit more of their riding happens in the afternoon: 55% of casual trips start between 12:00 and 19:00, compared with 50% of member trips. Follow-up question: are members concentrated in some neighborhoods? The trip data can't tell us, since it doesn't record where riders live.

<img src="visualizations/figA2_trip_distance.png" alt="Bar chart of one-way trips by straight-line distance, mostly under 1.5 miles" width="700">

**Figure A2.** One-way trips by straight-line distance from start to end station, half-mile bands, station network, 2024. Source: Bluebikes. Straight-line distance understates the real route, which follows streets.

68% of the 4,557,834 one-way trips are under 1.5 miles. Bluebikes is mostly used for short trips. That means a station only really helps people who live or work close to it, which is why station placement matters for equity.

<img src="visualizations/figA3_station_use_vs_income.png" alt="Scatter plot of each station's 2024 trips against its tract's median household income, with no clear trend" width="700">

**Figure A3.** Each station's 2024 trips against the median household income of its tract, 491 stations in the station network. Four stations are left out because their tract has no income estimate. Sources: Bluebikes, ACS 2020–2024. Points are partly see-through so overlaps show.

There is no clear upward or downward trend. Busy stations show up at low, middle and high incomes. Income alone doesn't seem to explain which stations get used. This is a correlation, not a cause, and it says nothing about the income of the riders themselves.
