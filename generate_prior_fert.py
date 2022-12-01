import argparse
import time
from dotenv import load_dotenv


load_dotenv()


from hestia_earth.distribution.prior_fert import generate_prior_fert_file


parser = argparse.ArgumentParser(description='Generating Fertiliser Use Priors File')
parser.add_argument('--overwrite', type=bool,
                    default=True,
                    help='Whether to overwrite existing prior file')
args = parser.parse_args()


def main():
    start_time = time.time()
    generate_prior_fert_file(overwrite=args.overwrite)
    print(f"Finished. Total time: {int(time.time() - start_time)} secs.")


if __name__ == "__main__":
    main()
