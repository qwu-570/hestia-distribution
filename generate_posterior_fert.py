import argparse
import time
from dotenv import load_dotenv


load_dotenv()


from hestia_earth.distribution.posterior_fert import update_all_post
from hestia_earth.distribution.prior_fert import generate_prior_fert_file


parser = argparse.ArgumentParser(description='Generating Fertiliser Posterior Files')
parser.add_argument('--overwrite', action='store_true',
                    help='Whether to overwrite existing file')
parser.add_argument('--country-id', type=str,
                    help='Region `@id` from Hestia glossary. Skip to process all countries')
parser.add_argument('--term-id', type=str,
                    help='Fertiliser term `@id` from Hestia glossary. Skip to process all fertilisers')
args = parser.parse_args()


def main():
    start_time = time.time()

    df_prior = generate_prior_fert_file(overwrite=args.overwrite)

    cols = [df_prior.columns.get_loc(args.country_id)] if args.country_id else list(range(len(df_prior.columns)))
    rows = [df_prior.index.get_loc(args.term_id)] if args.term_id else list(range(len(df_prior.index)))

    update_all_post(rows=rows, cols=cols, overwrite=args.overwrite)

    print(f"Finished. Total time: {int(time.time() - start_time)} secs.")


if __name__ == "__main__":
    main()
