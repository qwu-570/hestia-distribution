# Hestia Data Utils

Utils library to manipulate distributions on the Hestia platform

## Install

1. `pip install hestia_earth.distribution`

## Usage

1. To generate yield prior file for all products:
```
python generate_prior_yield.py --output='FAO_Yield_prior_per_product_per_country.pkl' --overwrite=True
```

This will write all prior statistics into the named pickle file.

2. To plot prior distribution by product by country:

```
python plot_prior_yield.py --country='GADM-GBR' --product='wheatGrain' --figname='prior-gbr-wheat.png'
```

This will call the default plotting option, equivilent to adding ```--type='prior_per_country_per_product'```

To plot FAO annual yield data, change --type to one of the four options: 'fao_per_country', 'fao_per_product', 'fao_per_country_per_product', 'world_mu_signma', e.g.

```
python plot_prior_yield.py --country='GADM-GBR' --figname='fao-yield-gbr-allProducts.png' --type='fao_per_country'
```

3. To plot the bivariate distribution of yield data for [Wheat, grain](https://hestia.earth/term/wheatGrain) in [United Kingdom](https://hestia.earth/term/GADM-GBR):

```
python plot_cycle_yield_distribution.py --product-name="Wheat, grain" --country-name="United Kingdom" --limit=100
```

This will take a sample size of `100` and create a `result.png` file with the distribution.

For more information, run `python plot_cycle_yield_distribution.py --help`.
