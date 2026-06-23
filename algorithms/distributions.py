import math

DISTRIBUTIONS = [
    {
        "id": "uniform",
        "name": "Uniforme",
        "params": [
            {"name": "a", "label": "a (mín)", "default": "0"},
            {"name": "b", "label": "b (máx)", "default": "1"},
        ],
    },
    {
        "id": "erlang",
        "name": "k-Erlang",
        "params": [
            {"name": "k",   "label": "k (forma)", "default": "2"},
            {"name": "lam", "label": "λ (tasa)",  "default": "1.0"},
        ],
    },
    {
        "id": "exponential",
        "name": "Exponencial",
        "params": [
            {"name": "lam", "label": "λ", "default": "1.0"},
        ],
    },
]


def uniform_transform(ri, a, b):
    """xi = a + (b - a) * ri"""
    return [a + (b - a) * r for r in ri]


def erlang_transform(ri, k, lam):
    """xi = -1/(k*λ) * ln(∏ (1 - r_i))  — groups ri in chunks of k."""
    k = max(1, int(k))
    results = []
    i = 0
    while i + k <= len(ri):
        product = 1.0
        for r in ri[i : i + k]:
            product *= max(1 - r, 1e-15)
        results.append(-1.0 / (k * lam) * math.log(product))
        i += k
    return results


def exp_transform(ri, lam):
    """xi = -1/λ * ln(1 - ri)"""
    results = []
    for r in ri:
        arg = max(1 - r, 1e-15)
        results.append(-1.0 / lam * math.log(arg))
    return results


def apply_distribution(dist_id, ri, params):
    if dist_id == "uniform":
        return uniform_transform(ri, params["a"], params["b"])
    if dist_id == "erlang":
        return erlang_transform(ri, params["k"], params["lam"])
    if dist_id == "exponential":
        return exp_transform(ri, params["lam"])
    return list(ri)
