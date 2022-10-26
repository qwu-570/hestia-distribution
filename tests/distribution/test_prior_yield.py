import os
from tests.utils import fixtures_path
from hestia_earth.distribution.utils.priors import read_prior_stats

from hestia_earth.distribution.prior_yield import (
    generate_prior_yield_file, calculate_worldwide_mean_sigma
)


fixtures_folder = os.path.join(fixtures_path, 'prior_files')
product_per_country_pkl_file = os.path.join(fixtures_folder, 'FAO_Yield_prior_per_product_per_country_n50.pkl')
product_per_country_csv_file = os.path.join(fixtures_folder, 'FAO_Yield_prior_per_product_per_country_n50.csv')


def test_generate_prior_yield_file_pkl():
    output = 'test_prior_yield.pkl'
    df_stats = generate_prior_yield_file(output, 50, True)
    assert os.path.exists(output)
    os.remove(output)

    df_expected = read_prior_stats(product_per_country_pkl_file)
    assert df_stats.equals(df_expected)


def test_generate_prior_yield_file_csv():
    output = 'test_prior_yield.csv'
    generate_prior_yield_file(output, 50, True)
    assert os.path.exists(output)
    df_output = read_prior_stats(output)
    os.remove(output)

    df_expected = read_prior_stats(product_per_country_csv_file)
    assert df_output.equals(df_expected)  # df_output.to_string() == df_expected.to_string()


def test_worldwide_mean_sigma():
    stats = calculate_worldwide_mean_sigma('wheatGrain')
    assert [round(s) for s in stats] == [3197, 1854, 371, 241]
