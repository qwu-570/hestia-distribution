from unittest.mock import patch
import os
from tests.utils import fixtures_path
from hestia_earth.distribution.utils.priors import read_prior_stats

from hestia_earth.distribution.prior_pest import (
    generate_prior_pest_file, get_fao_pest, get_prior
)

class_path = 'hestia_earth.distribution.prior_pest'
fixtures_folder = os.path.join(fixtures_path, 'prior_pest')


def test_get_fao_pest():
    val = get_fao_pest('GADM-GBR')
    assert len(val[0]) == 4


@patch('hestia_earth.distribution.utils.priors.write_to_storage')
@patch(f"{class_path}.get_country_ids", return_value=['GADM-AFG', 'GADM-ALB', 'GADM-AUT', 'GADM-COL', 'GADM-GBR'])
def test_generate_prior_pest_file(*args):
    result = generate_prior_pest_file(overwrite=True)
    result.to_csv(os.path.join(fixtures_folder, 'result.csv'))
    expected = read_prior_stats(os.path.join(fixtures_folder, 'result.csv'))
    assert result.to_csv() == expected.to_csv()


def read_prior_file(*args):
    with open(os.path.join(fixtures_folder, 'result.csv'), 'rb') as f:
        return f.read()


@patch('hestia_earth.distribution.utils.priors.load_from_storage', side_effect=read_prior_file)
def test_get_prior(*args):
    mu, sd = get_prior('GADM-GBR')
    assert mu == 2.9825000166893005
    assert sd == 0.9482281660508615


@patch('hestia_earth.distribution.utils.priors.load_from_storage', side_effect=read_prior_file)
def test_get_prior_empty(*args):
    # data is not present
    mu, sd = get_prior('GADM-UZB')
    assert mu is None
    assert sd is None


@patch('hestia_earth.distribution.utils.priors.load_from_storage', side_effect=read_prior_file)
def test_get_prior_missing(*args):
    # data is not present
    mu, sd = get_prior('region-eastern-africa')
    assert mu is None
    assert sd is None
