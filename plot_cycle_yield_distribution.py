# usage:
# 1. Install python-dotenv
# 2. Set your env variables in a `.env` file
# 3. Run `python plot_cycle_yield_distribution.py "Wheat, grain" "United Kingdom"`
from dotenv import load_dotenv
load_dotenv()


import seaborn as sns
import sys
import argparse
from hestia_earth.utils.api import search, download_hestia
from hestia_earth.utils.model import find_primary_product
from hestia_earth.utils.tools import list_average
from hestia_earth.data.distribution import YIELD_COLUMN, FERTILIZER_COLUMNS, cycle_yield_distribution

parser = argparse.ArgumentParser()
parser.add_argument('--output-file', type=str, default='result.png',
                    help='Filepath to save the result to as PNG. Defaults to "result.png"')
parser.add_argument('--limit', type=int, default=100,
                    help='Set the sample limit. Defaults to 100.')
parser.add_argument('--product-name', type=str,
                    help='Name of the product following Hestia Glossary.')
parser.add_argument('--country-name', type=str,
                    help='Name of the country where the product was grown, following Hestia Glossary.')
args = parser.parse_args()


def _filter_primary_product(product_name: str):
    def run_filter(cycle: dict):
        primary_product = find_primary_product(cycle) or {}
        product_value = list_average(primary_product.get('value', [0]))
        return primary_product.get('term', {}).get('name') == product_name and product_value > 0
    return run_filter


def main():
    cycles = search({
        "bool": {
            "must": [
                {
                    "match": {"@type": "Cycle"}
                },
                {
                    "nested": {
                        "path": "products",
                        "query": {
                            "match": {
                                "products.term.name": args.product_name
                            }
                        }
                    }
                },
                {
                    "match": {
                        "site.country.name": args.country_name
                    }
                }
            ],
            "must_not": [{"match": {"aggregated": True}}]
        }
    }, limit=args.limit)
    print('Found', len(cycles), 'cycles in total, restricting by product with yield...')

    cycle_ids = [c['@id'] for c in cycles]
    # make sure we only select where the product is the primary product
    cycles = [download_hestia(id, 'Cycle') for id in cycle_ids]
    cycles = list(filter(_filter_primary_product(args.product_name), cycles))
    print('Found', len(cycles), 'cycles')

    sns.set()
    print('Computing yield distribution...')
    df_yield = cycle_yield_distribution(cycles)

    hue='Phosphorus used'
    df_yield[hue] = (df_yield['Phosphorus (kg P2O5)'] > 0)
    df_yield.loc[:, hue] = df_yield[hue].map({True: 'Yes', False: 'No or unknown'}) # Replace boolean by string
    hue_order = ['Yes', 'No or unknown']

    print('Plotting...')
    sns.jointplot(
        data=df_yield, x=FERTILIZER_COLUMNS[0], y=YIELD_COLUMN, kind='kde', hue=hue, hue_order=hue_order
    ).savefig(args.output_file)


if __name__ == "__main__":
    main()
