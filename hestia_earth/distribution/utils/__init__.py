import numpy as np
from hestia_earth.utils.api import download_hestia


def is_nonempty_str(value): return (type(value) in [str, np.str_, np.string_]) and value != ''


def get_fert_group_name(fert_id: str):
    """
    Look up the fertiliser group (N, P2O5, K2O) of a HESTIA fertliser term

    Parameters
    ----------
    fert_id: str
        Inorganic or organic fertiliser term ID from HESTIA glossary, e.g. 'ammoniumNitrateKgN'.

    Returns
    -------
    str
        FAO fertiliser group, e.g. 'N', 'P2O5' or 'K2O'.
    """
    units = download_hestia(fert_id).get('units')
    return units.replace('kg ', '') if units else None
