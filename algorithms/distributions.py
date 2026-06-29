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
    {
        "id": "gamma",
        "name": "Gamma",
        "params": [
            {"name": "alpha", "label": "α (forma)", "default": "2"},
            {"name": "beta",  "label": "β (escala)", "default": "1.0"},
        ],
    },
    {
        "id": "normal",
        "name": "Normal",
        "params": [
            {"name": "mu",    "label": "μ",  "default": "0"},
            {"name": "sigma", "label": "σ",  "default": "1.0"},
        ],
    },
    {
        "id": "weibull",
        "name": "Weibull",
        "params": [
            {"name": "gamma", "label": "γ (loc)",   "default": "0"},
            {"name": "alpha", "label": "α (forma)",  "default": "2.0"},
            {"name": "beta",  "label": "β (escala)", "default": "1.0"},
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


def gamma_transform(ri, alpha, beta):
    """xᵢ = -(β/α) · ln ∏ᵢ₌₁^α (1-rᵢ)  — agrupa ri en bloques de α."""
    alpha = max(1, int(alpha))
    results = []
    i = 0
    while i + alpha <= len(ri):
        product = 1.0
        for r in ri[i:i + alpha]:
            product *= max(1 - r, 1e-15)
        results.append(-beta / alpha * math.log(product))
        i += alpha
    return results


def normal_transform(ri, mu, sigma):
    """xᵢ = (Σᵢ₌₁¹² rᵢ - 6)·σ + μ  — aproximación de 12 uniformes."""
    results = []
    i = 0
    while i + 12 <= len(ri):
        z = sum(ri[i:i + 12]) - 6
        results.append(z * sigma + mu)
        i += 12
    return results


def weibull_transform(ri, gamma, alpha, beta):
    """xᵢ = γ + β·(-ln(1-rᵢ))^(1/α)"""
    results = []
    for r in ri:
        arg = max(1 - r, 1e-15)
        results.append(gamma + beta * (-math.log(arg)) ** (1.0 / alpha))
    return results


def apply_distribution(dist_id, ri, params):
    if dist_id == "uniform":
        return uniform_transform(ri, params["a"], params["b"])
    if dist_id == "erlang":
        return erlang_transform(ri, params["k"], params["lam"])
    if dist_id == "exponential":
        return exp_transform(ri, params["lam"])
    if dist_id == "gamma":
        return gamma_transform(ri, params["alpha"], params["beta"])
    if dist_id == "normal":
        return normal_transform(ri, params["mu"], params["sigma"])
    if dist_id == "weibull":
        return weibull_transform(ri, params["gamma"], params["alpha"], params["beta"])
    return list(ri)
