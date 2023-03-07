import pandas as pd
import numpy as np

from .log import logger
from .utils import (
    SIGMA_SCALER, get_stats_from_df, get_country_ids,
    WEIGHTED_AVG_HEADER, weighted_avg_and_cov
    )
from .utils.storage import file_exists
from .utils.fao import get_fao_pestuse, get_mean_std_per_country_per_product, get_cropland_area
from .utils.priors import FOLDER, read_prior_stats, generate_and_save_priors

PRIOR_PEST_FILENAME = 'FAO_Pest_prior_per_country.csv'
PEST_COLUMN = 'Pesticides (total)'
PEST_COLUMN_NEW = 'pesticides_total'


def get_fao_pest(country_id: str, n_years: int = 10):
    """
    Look up the FAO pesticide use per country from the glossary.

    Parameters
    ----------
    country_id: str
        Region `@id` from Hestia glossary, e.g. 'GADM-GBR', or 'region-south-america'.
    n_years: int
        Number of years (in reverse chronological order) of FAO data record to get. Defaults to `10` years.

    Returns
    -------
    nunpy.array or None
        A 2-D array with years and pesticide use values from FAO pesticide record, if successful.
    """
    return get_fao_pestuse(country_id, PEST_COLUMN, n_years=n_years)


def _get_pest_priors():
    country_ids = get_country_ids()
    df_stats = pd.DataFrame(columns=country_ids+[WEIGHTED_AVG_HEADER], index=[PEST_COLUMN_NEW])

    area_weights = [get_cropland_area(country_id) for country_id in df_stats.columns]

    logger.info(f'Processing priors for {PEST_COLUMN}...')
    pest_means = []
    weights = []
    for country_index, country_id in enumerate(df_stats.columns):
        stats = get_mean_std_per_country_per_product(PEST_COLUMN, country_id, get_fao_pestuse)
        if None not in stats:
            df_stats.loc[PEST_COLUMN_NEW, country_id] = stats[0], stats[1]*SIGMA_SCALER, stats[2], stats[1]
            if not np.isnan(area_weights[country_index]):
                pest_means.append(stats[0])
                weights.append(area_weights[country_index])
    world_mean = weighted_avg_and_cov(pest_means, weights) if sum(weights) > 0 else np.nan

    df_stats.loc[PEST_COLUMN_NEW, WEIGHTED_AVG_HEADER] = world_mean

    df_stats.index.rename('term.id', inplace=True)
    logger.info(f'Processing finished. Worldwide mean = {world_mean[0]}')
    return df_stats


def generate_prior_pest_file(overwrite=False):
    """
    Return all prior statistics (means, std and n_years) of FAO pesticide use from a CSV file.
    If prior file exisits, prior data will be read in; otherwise, generate priors and stores it on disk.

    Parameters
    ----------
    overwrite: bool
        Optional - whether to overwrite existing prior file or not.

    Returns
    -------
    pd.DataFrame
        The prior of the means.
    """
    filepath = f"{FOLDER}/{PRIOR_PEST_FILENAME}"
    read_existing = file_exists(filepath) and not overwrite
    return read_prior_stats(filepath) if read_existing else generate_and_save_priors(filepath, _get_pest_priors)


def get_prior(country_id: str):
    """
    Return prior data for a given country. Data is read from the file containing all prior data.

    Parameters
    ----------
    country_id: str
        Region `@id` from Hestia glossary, e.g. 'GADM-GBR', or 'region-south-america'.

    Returns
    -------
    tuple(mu, sd)
        Mean value (mu) and worldwide/regional sd (sigma). Could be None is no prior found for the combination.
    """
    df = read_prior_stats(f"{FOLDER}/{PRIOR_PEST_FILENAME}")
    mu, sigma = get_stats_from_df(df, country_id, PEST_COLUMN_NEW)
    if mu is not None:
        _mu, _cov = get_stats_from_df(df, WEIGHTED_AVG_HEADER, PEST_COLUMN_NEW)
        sigma = max(_cov * mu, sigma)
    return mu, sigma
