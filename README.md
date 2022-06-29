# Hestia Data Utils

Utils library to manipulate data on the Hestia platform

## Install

1. `pip install hestia_earth.data`

## Usage

To plot the distribution of yield data for [Wheat, grain](https://hestia.earth/term/wheatGrain) in [United Kingdom](https://hestia.earth/term/GADM-GBR):

```
python plot_cycle_yield_distribution.py --product-name="Wheat, grain" --country-name="United Kingdom" --limit=100
```

This will take a sample size of `100` and create a `result.png` file with the distribution.

For more information, run `python plot_cycle_yield_distribution.py --help`.
