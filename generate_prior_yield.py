from dotenv import load_dotenv
load_dotenv()


import argparse
import time
from hestia_earth.distribution.prior_yield import generate_prior_yield_file

parser = argparse.ArgumentParser(description='Generating Yield Priors File')
parser.add_argument('--input', type=str,
                    default='region-crop-cropGroupingFaostatProduction-yield.csv',
                    help='Input FAO yield data lookup file')
parser.add_argument('--output', type=str,
                    default='FAO_Yield_prior_per_product_per_country.pkl',
                    help='path to output CSV or PKL file')
parser.add_argument('--overwrite', type=bool,
                    default=False,
                    help='Whether to overwrite existing prior file')
args = parser.parse_args()


def main():
    start_time = time.time()
    generate_prior_yield_file(args.output, args.overwrite)
    print(f"Finished. Total time: {int(time.time() - start_time)} secs.")


if __name__ == "__main__":
    main()
