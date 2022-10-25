import pandas as pd
import os
import json
from tests.utils import fixtures_path

from hestia_earth.distribution.cycle_yield import cycle_yield_distribution

fixtures_folder = os.path.join(fixtures_path, 'cycle_yield')


def _round_column(df, col):
    df[col] = df[col].apply(lambda x: round(x, 0))
    return df


def test_cycle_yield_distribution():
    with open(f"{fixtures_folder}/cycles.jsonld", encoding='utf-8') as f:
        cycles = json.load(f)

    expected = pd.read_csv(os.path.join(fixtures_folder, 'distribution.csv'), index_col='id')
    result = cycle_yield_distribution(cycles)
    result.index.name = 'id'
    _round_column(result, 'Grain yield (kg/ha)')
    _round_column(result, 'Nitrogen (kg N)')
    result.to_csv('distribution.csv')
    assert result.to_csv() == expected.to_csv()
