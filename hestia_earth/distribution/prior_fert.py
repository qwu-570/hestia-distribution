import os
import pandas as pd
from hestia_earth.distribution.log import logger
from hestia_earth.utils.lookup import download_lookup

from .utils.fao import (
    LOOKUP_FERTUSE, FERT_GROUPS, get_fao_fertuse, get_mean_std_per_country_per_product
)
from .utils import get_fert_group_name, SIGMA_DUMMY
from .utils.priors import read_prior_stats, generate_and_save_priors


def get_fao_fert(country_code: str, fert_id: str, n_years: int = 10):
    """
    Look up the FAO yield per country per product from the glossary.

    Parameters
    ----------
    country_code : str
        GADM country code, e.g. 'GADM-GBR', or a region name, e.g. 'region-south-america'.
    fert_id: str
        Inorganic or organic fertiliser term ID from HESTIA glossary, e.g. 'ammoniumNitrateKgN'.
    n_years: int
        number of years (in reverse chronological order) of FAO data record to get, default 10 years.
    Returns
    -------
    nunpy.array or None
        A 2-D array with years and yield values from FAO yield record, if successful.
    """

    fert_group = get_fert_group_name(fert_id)
    return get_fao_fertuse(country_code, FERT_GROUPS[fert_group], n_years=n_years)


def get_fert_priors_NPK(n_rows: int = 3):
    """
    Returns FAO fert use priors as a DataFrame for all products for all countries and regions.

    Parameters
    ----------
    n_rows: int
        max number of rows to return
    Returns
    -------
    pd.DataFrame
        a dataframe stores all prior information (mu, sigma_of_mu, and n_years, sigma)
    """
    fert_lookup = download_lookup(LOOKUP_FERTUSE)
    countries = pd.Series(fert_lookup['termid']).drop_duplicates()
    # idx = FERT_GROUPS.values()[:min(n_rows, len(FERT_GROUPS))]
    df_stats = pd.DataFrame(columns=countries, index=FERT_GROUPS.values())[:n_rows]

    for fert_id in FERT_GROUPS.values():
        # fert_group = get_fert_group_name(fert_id)
        logger.info(f'Processing {fert_id}...')
        for gadm_code in fert_lookup['termid']:
            stats = get_mean_std_per_country_per_product(fert_id, gadm_code, get_fao_fertuse)
            if None not in stats:
                df_stats.loc[fert_id, gadm_code] = stats[0], stats[1], stats[2], SIGMA_DUMMY

    logger.info('Processing finished.')
    return df_stats


def generate_prior_fert_file(prior_file: str, overwrite=False):
    """
    Return all prior statistics (means, std and n_years) of FAO fertiliser use from a CSV file.
    If prior file exisits, prior data will be read in; otherwise, generate priors and store into prior_filename path.

    Parameters
    ----------
    prior_file: str
        Output csv file of FAO prior data, if it doesn't exist yet. Otherwise, read in from it.
    overwrite: bool
        Optional - whether to overwrite existing prior file or not.

    Returns
    -------
    pd.DataFrame
        df_stats stores the prior of the means
    """

    read_existing = os.path.exists(prior_file) and not overwrite
    return read_prior_stats(prior_file) if read_existing else generate_and_save_priors(prior_file, get_fert_priors_NPK)
