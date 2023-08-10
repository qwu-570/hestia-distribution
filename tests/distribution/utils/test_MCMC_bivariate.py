from unittest.mock import patch
import os
import pandas as pd
from tests.utils import fixtures_path

from hestia_earth.distribution.utils.MCMC_bivariate import calculate_fit_2d

class_path = 'hestia_earth.distribution.utils.MCMC_bivariate'


def fake_generate_likl_file(folder: str):
    def run(country_id, product_id, *args):
        likl_file = os.path.join(fixtures_path, folder, 'likelihood_files', f"{'_'.join([country_id, product_id])}.csv")
        return pd.read_csv(likl_file, na_values='-') if os.path.exists(likl_file) else pd.DataFrame()
    return run


@patch(f"{class_path}.generate_likl_file", side_effect=fake_generate_likl_file('utils'))
def test_calculate_fit_2d_yield_vs_n(*args):
    likelihood_a, *args = calculate_fit_2d([150, 3500], 'GADM-GBR', 'wheatGrain')
    likelihood_b, *args = calculate_fit_2d([150, 8500], 'GADM-GBR', 'wheatGrain')
    assert likelihood_a < 0.05
    assert likelihood_b > 0.9
