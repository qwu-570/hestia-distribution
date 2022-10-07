import numpy as np


def is_nonempty_str(value): return (type(value) in [str, np.str_, np.string_]) and value != ''
