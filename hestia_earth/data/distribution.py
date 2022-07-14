import pandas as pd
from hestia_earth.utils.model import find_primary_product
from hestia_earth.utils.tools import list_sum, list_average


YIELD_COLUMN = 'Grain yield (kg/ha)'
FERTILIZER_COLUMNS = [
    'Nitrogen (kg N)',
    'Phosphorus (kg P2O5)',
    'Sulphur (kg K2O)',
    'Magnesium (kg Mg)',
    'FertCompleteness'
]
FERTILIZER_UNITS = [
    'kg N',
    'kg P2O5',
    'kg K2O',
    'kg Mg'
]


def _cycle_fertilizers(cycle: dict):
    fertilizers = [
        i for i in cycle.get('inputs', []) if i.get('term', {}).get('termType') in [
            'inorganicFertilizer',
            'organicFertilizer'
        ] and list_sum(i.get('value', []), 0) > 0
    ]
    fert_array = [0, 0, 0, 0]  # init to 0 for each units
    for input in fertilizers:
        for index, fertiliser in enumerate(FERTILIZER_UNITS):
            if input.get('term', {}).get('units') == fertiliser:
                fert_array[index] = fert_array[index] + list_sum(input.get('value'))
    return fert_array


def cycle_yield_distribution(cycles: list):
    df = pd.DataFrame(index=list(map(lambda c: c.get('@id'), cycles)), columns=[YIELD_COLUMN] + FERTILIZER_COLUMNS)

    for cycle in cycles:
        value = list_average(find_primary_product(cycle).get('value'))
        df.loc[cycle.get('@id')] = [value] + _cycle_fertilizers(cycle) + [cycle.get('dataCompleteness')['fertilizer']]

    return df
