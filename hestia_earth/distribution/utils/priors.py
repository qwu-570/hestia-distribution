import os
import pandas as pd

from hestia_earth.distribution.log import logger
from . import is_nonempty_str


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


def read_prior_stats(prior_filename: str):
    logger.info(f'Reading existing file {prior_filename}')
    filename, file_ext = os.path.splitext(prior_filename)
    return READ_BY_TYPE.get(file_ext)(prior_filename)


def generate_and_save_priors(prior_filename: str, func, n_rows=10000):
    """
    Return all prior statistics (means, std and n_years) of FAO fertiliser use from a CSV file.
    If prior file exisits, prior data will be read in; otherwise, generate priors and store into prior_filename path.

    Parameters
    ----------
    prior_filename: str
        Output csv file of FAO prior data, if it doesn't exist yet. Otherwise, read in from it.
    func: function
        prior function to use, e.g. get_yield_priors, get_fert_priors_NPK
    n_rows: int
        number of rows to return, default 10,000 rows
    Returns
    -------
    pd.DataFrame
        df_stats stores the prior of the means
    """
    logger.info(f'Generating prior file to {prior_filename}.')
    filename, file_ext = os.path.splitext(prior_filename)
    df_stats = func(n_rows)
    WRITE_BY_TYPE.get(file_ext)(df_stats, prior_filename)
    return df_stats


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
    df_stats = read_prior_stats(prior_filename)

    country_name = ' '.join(country_code.split('-')[1:])
    vals = df_stats.loc[product_id, country_code]

    if type(vals) == float:
        logger.error(f'No result of {product_id} from {country_name}')
        return None
    else:
        return [float(v) for v in vals.strip('()').split(',')] if is_nonempty_str(vals) else vals
