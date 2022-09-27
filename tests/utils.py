import os

fixtures_path = os.path.abspath('tests/fixtures')
COLLECTION = {'collection': 'collection', 'ee_type': 'ee_type'}


def get_results(response: dict): return list(map(lambda f: f.get('properties'), response.get('features')))


def get_result(response: dict, key: str): return get_results(response)[0].get(key)
