"""Quantile classes, used for every income group and use group in the project.

We use mapclassify's Quantiles scheme, as in Assignment 4: each class holds (about) the
same number of areas. Every map, chart and table that splits areas into fifths or thirds
calls this one function, so they all use the same cut points.
"""

import mapclassify
import pandas as pd


def quantile_groups(values, k):
    """Split a column into k quantile classes, numbered 1 (lowest) to k (highest).

    values: a pandas Series, for example tracts["median_hh_income"]
    k:      how many classes, for example 5 for fifths (quintiles) or 3 for thirds

    Missing values cannot be classed, so they get class 0.

    Returns two things:
      groups: a Series with the class of every row, in the same order as values
      edges:  the class boundaries, lowest value first; class i runs from edges[i - 1]
              (not included) up to edges[i] (included)
    """
    known = values.dropna()
    scheme = mapclassify.Quantiles(known, k=k)

    groups = pd.Series(0, index=values.index)       # start everyone at 0: no value
    groups.loc[known.index] = scheme.yb + 1         # yb counts classes from 0, so add 1

    edges = [known.min()] + list(scheme.bins)       # scheme.bins holds the top of each class
    return groups, edges
