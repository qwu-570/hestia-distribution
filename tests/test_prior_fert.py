import pandas as pd
import os
from tests.utils import fixtures_path
from hestia_earth.distribution.prior_fert import (
    get_fert_priors_NKP, generate_prior_fert_file, FERT_GROUPS, get_fao_fert
)
from hestia_earth.distribution.utils.priors import get_prior_by_country_by_product, read_prior_stats


fixtures_folder = os.path.join(fixtures_path, 'prior_files')
product_per_country_pkl_file = os.path.join(fixtures_folder, 'FAO_fert_prior_per_country.pkl')
product_per_country_csv_file = os.path.join(fixtures_folder, 'FAO_fert_prior_per_country.csv')


def test_get_fao_fert():
    val1 = get_fao_fert('GADM-GBR', 'inorganicNitrogenFertiliserUnspecifiedKgN')
    val2 = get_fao_fert('GADM-GBR', 'manureDryKgN')
    assert (val1 == val2).all()


"""
def test_get_fao_name():
    assert get_FAO_name('wheatGrain') == 'Wheat'
    assert get_FAO_name('inorganicNitrogenFertiliserUnspecifiedKgN') == 'N'
"""


def test_get_fertuse_priors():
    df_expected = pd.read_pickle(product_per_country_pkl_file)
    df_stats = get_fert_priors_NKP()
    assert df_stats.to_string() == df_expected.to_string()


def test_get_prior_by_country_by_product():
    vals = get_prior_by_country_by_product(product_per_country_pkl_file, 'GADM-AFG', FERT_GROUPS['N'])
    assert [round(v) for v in vals] == [8, 5, 10, -999]


def test_generate_prior_fert_nkp_pkl():
    output = 'test_prior_fert_npk.pkl'
    df_stats = generate_prior_fert_file(output, overwrite=True, NKP_only=True)
    assert os.path.exists(output)
    os.remove(output)

    df_expected = read_prior_stats(product_per_country_pkl_file)
    assert df_stats.to_string() == df_expected.to_string()


def test_generate_prior_fert_all_pkl():
    output = 'test_prior_fert_all.pkl'
    df_stats = generate_prior_fert_file(output, overwrite=True, NKP_only=False)
    assert os.path.exists(output)
    os.remove(output)

    df_expected = read_prior_stats(product_per_country_pkl_file)
    assert df_stats.to_string() == df_expected.to_string()


def test_generate_prior_fert_file_csv():
    output = 'test_prior_fert.csv'
    generate_prior_fert_file(output, True)
    assert os.path.exists(output)
    df_output = read_prior_stats(output)
    os.remove(output)

    df_expected = read_prior_stats(product_per_country_csv_file)
    assert df_output.to_string() == df_expected.to_string()
