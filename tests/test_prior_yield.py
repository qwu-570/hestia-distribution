import pandas as pd
import os
from tests.utils import fixtures_path
from hestia_earth.distribution.prior_yield import (
    _read_prior_stats,
    get_yield_priors, generate_prior_yield_file, calculate_worldwide_mean_sigma,
    get_prior_by_country_by_product
)


fixtures_folder = os.path.join(fixtures_path, 'prior_yield')
product_per_country_pkl_file = os.path.join(fixtures_folder, 'FAO_Yield_prior_per_product_per_country.pkl')
product_per_country_csv_file = os.path.join(fixtures_folder, 'FAO_Yield_prior_per_product_per_country.csv')


def test_get_yield_priors():
    df_expected = pd.read_pickle(product_per_country_pkl_file)
    df_stats = get_yield_priors()
    assert df_stats.to_string() == df_expected.to_string()


def test_get_prior_by_country_by_product():
    vals = get_prior_by_country_by_product(product_per_country_pkl_file, 'GADM-AFG', 'wheatGrain')
    assert [round(v) for v in vals] == [2001, 182, 10, -999]


def test_generate_prior_yield_file_pkl():
    output = 'test_prior.pkl'
    df_stats = generate_prior_yield_file(output, True)
    assert os.path.exists(output)
    os.remove(output)

    df_expected = _read_prior_stats(product_per_country_pkl_file)
    assert df_stats.to_string() == df_expected.to_string()


def test_generate_prior_yield_file_csv():
    output = 'test_prior.csv'
    generate_prior_yield_file(output, True)
    assert os.path.exists(output)
    df_output = _read_prior_stats(output)
    os.remove(output)

    df_expected = _read_prior_stats(product_per_country_csv_file)
    assert df_output.to_string() == df_expected.to_string()


def test_worldwide_mean_sigma():
    stats = calculate_worldwide_mean_sigma('wheatGrain')
    assert [round(s) for s in stats] == [3197, 1854, 371, 241]
