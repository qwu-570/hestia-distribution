import os
import pandas as pd
import numpy as np
from hestia_earth.utils.lookup import download_lookup

from .log import logger
from .utils import is_nonempty_str
from .utils.fao import LOOKUP_YIELD, get_fao_yield, create_df_fao


def get_mean_std_per_country_per_product(product_id: str, gadm_code: str):
    """
    Returns the means and standard deviations of FAO yield for a specific country/region for a specific product.

    Parameters
    ----------
    product_id: str
        Crop product term ID from HESTIA glossary, e.g. 'wheatGrain'.
    GADM_code : str
        GADM country code, e.g. 'GADM-GBR', or a region name, e.g. 'region-south-america'.

    Returns
    -------
    list or None
        A list of [mu, sigma, n_years] values, if successful. Otherwise, return None.
    """

    yields10yr = get_fao_yield(gadm_code, product_id, n_years=10)
    value = yields10yr[1] if (yields10yr is not None) and len(yields10yr) > 0 else None
    return (value.mean(), value.std(), len(value)) if value is not None else (None, None, None)


def calculate_worldwide_mean_sigma(product_id: str):
    """
    Calculate the means and sigmas for worldwide means and standard deviations of FAO yield for a specific product.

    Parameters
    ----------
    product_id: str
        Crop product term ID from HESTIA glossary, e.g. 'wheatGrain'.

    Returns
    -------
    list of statstical values:
        means of worldwide means, std of worldwide means, mean of worldwide std, std of worldwide std
    """
    df_fao = create_df_fao()
    world_means = []
    world_sigmas = []
    for gadm_code, row in df_fao.iterrows():
        stats = get_mean_std_per_country_per_product(product_id, gadm_code)
        if None not in stats:
            world_means.append(stats[0])
            world_sigmas.append(stats[1])
    world_means = np.array(world_means)
    world_sigmas = np.array(world_sigmas)
    return [world_means.mean(), world_means.std(), world_sigmas.mean(), world_sigmas.std()]


def get_yield_priors():
    """
    Returns FAO yield priors as a DataFrame for all products for all countries and regions.

    Returns
    -------
    pd.DataFrame
        a dataframe stores all prior information (mu, sigma, and n_years)
    """
    term_lookup = download_lookup('crop.csv')
    yield_lookup = download_lookup(LOOKUP_YIELD)

    df_stats = pd.DataFrame(columns=yield_lookup['termid'], index=term_lookup['termid'])

    for i, product_id in enumerate(term_lookup['termid']):
        logger.info(f'Processing {product_id}...')
        for gadm_code in yield_lookup['termid']:
            stats = get_mean_std_per_country_per_product(product_id, gadm_code)
            if None not in stats:
                df_stats.loc[product_id, gadm_code] = stats[0], stats[1], stats[2], -999
    logger.info('Processing finished.')
    return df_stats


READ_BY_TYPE = {
    '.pkl': lambda x: pd.read_pickle(x),
    '.csv': lambda x: pd.read_csv(x, na_values='-', index_col=['term.id']),
    None: lambda x: logger.error('Unsupported file type.')
}


WRITE_BY_TYPE = {
    '.pkl': lambda df, filename: df.to_pickle(filename),
    '.csv': lambda df, filename: df.to_csv(filename, na_rep='-', index=True, index_label='term.id'),
    None: lambda df, filename: logger.error('Unsupported file type.')
}


def _read_prior_stats(prior_filename: str):
    logger.info(f'Reading existing file {prior_filename}')
    filename, file_ext = os.path.splitext(prior_filename)
    return READ_BY_TYPE.get(file_ext)(prior_filename)


def _generate_and_save_prior_stats(prior_filename: str):
    logger.info(f'Generating prior file to {prior_filename}.')
    filename, file_ext = os.path.splitext(prior_filename)
    df_stats = get_yield_priors()
    WRITE_BY_TYPE.get(file_ext)(df_stats, prior_filename)
    return df_stats


def generate_prior_yield_file(prior_filename: str, overwrite=False):
    """
    Return all prior statistics (means, std and n_years) of FAO yield from a CSV file.
    If prior file exisits, prior data will be read in; otherwise, generate priors and store into prior_filename path.

    Parameters
    ----------
    prior_filename: str
        Output csv file of FAO prior data, if it doesn't exist yet. Otherwise, read in from it.
    overwrite: bool
        Optional - whether to overwrite existing prior file or not.

    Returns
    -------
    pd.DataFrame
        df_stats stores the prior of the means
    """

    read_existing = os.path.exists(prior_filename) and not overwrite
    return _read_prior_stats(prior_filename) if read_existing else _generate_and_save_prior_stats(prior_filename)


def get_prior_by_country_by_product(prior_filename: str, country_code: str, product_id: str):
    """
    Return prior statistics (means, std and n_years) of FAO yield for one product for one country.

    Parameters
    ----------
    prior_filename: str
        Existing .pkl or .csv file of yield prior data.
    country_code : str
        GADM country code, e.g. 'GADM-GBR', or a region name, e.g. 'region-south-america'.
    product_id: str
        Crop product term ID from HESTIA glossary, e.g. 'wheatGrain'.

    Returns
    -------
    list or None
        list of four values: mu, sigma, n_years and -999 (placeholder for sigma_of_mu)), or None if unsuccssful.
    """
    df_stats = _read_prior_stats(prior_filename)

    country_name = ' '.join(country_code.split('-')[1:])
    vals = df_stats.loc[product_id, country_code]

    if type(vals) == float:
        logger.error(f'No result of {product_id} from {country_name}')
        return None
    else:
        return [float(v) for v in vals.strip('()').split(',')] if is_nonempty_str(vals) else vals
