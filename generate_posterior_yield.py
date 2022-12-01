import argparse
import time
import os
from dotenv import load_dotenv
from hestia_earth.distribution.posterior_yield import update_all_post
from hestia_earth.distribution.prior_yield import generate_prior_yield_file


load_dotenv()

parser = argparse.ArgumentParser(description='Generating Yield Posterior Files')
parser.add_argument('--overwrite', type=bool,
                    default=False,
                    help='Whether to overwrite the existing prior, likelihood and posterior files.')
parser.add_argument('--country-id', type=str,
                    help='Region `@id` from Hestia glossary. Skip to process all countries')
parser.add_argument('--product-id', type=str,
                    help='Product term `@id` from Hestia glossary. Skip to process all products')
args = parser.parse_args()


def main():
    start_time = time.time()

    df_prior = generate_prior_yield_file(overwrite=args.overwrite)

    cols = [df_prior.columns.get_loc(args.country_id)] if args.country_id else list(range(len(df_prior.columns)))
    rows = [df_prior.index.get_loc(args.product_id)] if args.product_id else list(range(len(df_prior.index)))

    update_all_post(rows=rows, cols=cols, overwrite=args.overwrite)

    print(f"Finished. Total time: {int(time.time() - start_time)} secs.")


if __name__ == "__main__":
    main()
