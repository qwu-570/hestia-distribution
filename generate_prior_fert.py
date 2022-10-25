import argparse
import time
from dotenv import load_dotenv
from hestia_earth.distribution.prior_fert import generate_prior_fert_file

load_dotenv()

parser = argparse.ArgumentParser(description='Generating Fertiliser Use Priors File')
parser.add_argument('--input', type=str,
                    default='region-inorganicFertiliser-usePerAreaOfCropland.csv',
                    help='Input FAO fertiliser use data lookup file')
parser.add_argument('--output', type=str,
                    default='FAO_fert_prior_per_country.pkl',
                    help='path to output CSV or PKL file')
parser.add_argument('--overwrite', type=bool,
                    default=False,
                    help='Whether to overwrite existing prior file')
args = parser.parse_args()


def main():
    start_time = time.time()
    generate_prior_fert_file(args.output, args.overwrite)
    print(f"Finished. Total time: {int(time.time() - start_time)} secs.")


if __name__ == "__main__":
    main()
