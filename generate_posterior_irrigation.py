import argparse
import time
from dotenv import load_dotenv


load_dotenv()


from hestia_earth.distribution.posterior_irrigation import update_all_post


parser = argparse.ArgumentParser(description='Generating Irrigation Posterior Files')
parser.add_argument('--overwrite', action='store_true',
                    help='Whether to overwrite existing file')
parser.add_argument('--country-id', type=str, required=True,
                    help='Region `@id` from Hestia glossary')
args = parser.parse_args()


def main():
    start_time = time.time()

    update_all_post(args.country_id, overwrite=args.overwrite)

    print(f"Finished. Total time: {int(time.time() - start_time)} secs.")


if __name__ == "__main__":
    main()
