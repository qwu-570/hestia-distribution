import pandas as pd
import numpy as np
from hestia_earth.utils.lookup import download_lookup, get_table_value, column_name

from . import is_nonempty_str

LOOKUP_YIELD = 'region-crop-cropGroupingFaostatProduction-yield.csv'


def create_df_fao():
    """
    Create a DataFrame to store all FAO crop yield data.
    This DataFrame can be used by plotting functions, especially with multiple subplots.

    Returns
    -------
    pd.DataFrame
        a DataFrame to store all FAO crop yield data, with index of country codes and column names of FAO crop terms.
    """
    lookup = download_lookup(LOOKUP_YIELD)
    fao_products = lookup.dtype.names[1:]

    df_fao = pd.DataFrame(index=lookup['termid'], columns=fao_products)

    for country_code in lookup['termid']:
        for product_name in fao_products:
            fao_yields = get_table_value(lookup, 'termid', country_code, column_name(product_name))
            df_fao.loc[country_code, product_name] = fao_yields
    return df_fao


def get_df_fao_samples(n_samples: int = 100):
    df = create_df_fao()
    return df.loc[:n_samples]


def get_FAO_crop_name(product_id: str):
    """
    Look up the FAO term from HESTIA crop term

    Parameters
    ----------
    product_id: str
        Crop product term ID from HESTIA glossary, e.g. 'wheatGrain'.

    Returns
    -------
    str
        FAO Crop product term, e.g. 'Wheat'.
    """
    lookup = download_lookup('crop.csv')
    return get_table_value(lookup, 'termid', product_id, column_name('cropGroupingFaostatProduction'))


def fao_str_record_to_array(fao_str: str, output_type=np.int32, n_years: int = 10, scaler: int = 10):
    """
    convert FAO string records to np.array, and rescale if needed.

    Parameters
    ----------
    fao_str: str
        a string with time-series data read from FAO lookup file
    output_type: dtype
        output data type, default np.int32
    n_years: int
        only fecth the latest N year of data, it will be restricted to any integer between 0 and 70
    scaler: int
        scaler for converting FAO unit to HESTIA unit, default 10 for converting from hg/ha to kg/ha.
        This scaler will only be applied to the data array, not the year array.


    Returns
    -------
    np.array
        FAO Crop product term, e.g. 'Wheat'.
    """
    values = [r.split(":") for r in [r for r in fao_str.split(";")]]

    if ['-'] in values:
        values.pop(values.index(['-']))

    n_years = min(max(0, n_years), 70)

    vals = np.array(values).transpose().astype(output_type)
    vals[1] = vals[1] / scaler
    gap = max(vals[0]) - min(vals[0]) + 1
    return vals[:, -min(n_years, gap):]


def get_fao_yield(country_code: str, product_id: str, n_years: int = 10):
    """
    Look up the FAO yield per country per product from the glossary.

    Parameters
    ----------
    country_code : str
        GADM country code, e.g. 'GADM-GBR', or a region name, e.g. 'region-south-america'.
    product_id: str
        Crop product term ID from HESTIA glossary, e.g. 'wheatGrain'.

    Returns
    -------
    nunpy.array or None
        A 2-D array with years and yield values from FAO yield record, if successful.
    """
    lookup = download_lookup(LOOKUP_YIELD)
    product_name = get_FAO_crop_name(product_id)
    yield_str = get_table_value(lookup, 'termid', country_code, column_name(product_name))
    return fao_str_record_to_array(yield_str, n_years=n_years) if is_nonempty_str(yield_str) else None
