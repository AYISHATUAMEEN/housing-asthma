"""Estimation helpers: weighted linear probability models with AHS replicate-weight variances, and
property-level OLS with absorbed fixed effects and cluster-robust (CR1) errors."""
import numpy as np, pandas as pd
from scipy import stats
import samples as S


def design(df, terms, base=None):
    """Dummy-code categorical terms (strings) and pass numeric ones through. base: {term: reference level}."""
    base = base or {}
    cols, names = [np.ones(len(df))], ["const"]
    for t in terms:
        s = df[t]
        if not pd.api.types.is_numeric_dtype(s):
            levels = sorted(s.astype(str).unique())
            ref = base.get(t, levels[0])
            for lv in levels:
                if lv != ref:
                    cols.append((s.astype(str) == lv).to_numpy(float)); names.append(f"{t}[{lv}]")
        else:
            cols.append(s.to_numpy(float)); names.append(t)
    X = np.column_stack(cols)
    if np.isnan(X).any():
        raise ValueError("missing values in model terms: " + ", ".join(n for n, c in zip(names, X.T) if np.isnan(c).any()))
    keep = X.std(axis=0) > 0
    keep[0] = True
    return X[:, keep], [n for n, k in zip(names, keep) if k]


def wls(X, y, w):
    Xw = X * w[:, None]
    return np.linalg.lstsq(Xw.T @ X, Xw.T @ y, rcond=None)[0]


def lpm_rep(df, y, terms, wcol, repcols, base=None, report=None):
    """Weighted LPM; replicate-weight SEs (var = 4/160 * sum (b_r - b)^2). Returns dict of {coef: (b, se, z, p)} for report terms."""
    d = df[df[wcol] > 0]
    d = d[d[y].notna()]
    num = [t for t in terms if pd.api.types.is_numeric_dtype(d[t])]
    d = d.dropna(subset=num)  # complete cases on numeric predictors (e.g. trigger count)
    X, names = design(d, terms, base)
    yy = d[y].to_numpy(float); w = d[wcol].to_numpy(float)
    b = wls(X, yy, w)
    R = d[repcols].to_numpy(float)
    B = np.array([wls(X, yy, R[:, r]) for r in range(R.shape[1])])
    se = np.sqrt(S.REP_K * ((B - b) ** 2).sum(axis=0))
    out = {}
    for i, n in enumerate(names):
        if report is None or any(n.startswith(r) for r in report):
            z = b[i] / se[i] if se[i] > 0 else np.nan
            out[n] = {"b": float(b[i]), "se": float(se[i]), "z": float(z), "p": float(2 * stats.norm.sf(abs(z))),
                      "ci": [float(b[i] - 1.96 * se[i]), float(b[i] + 1.96 * se[i])]}
    return out, {"n": int(len(d)), "weighted_n": float(w.sum())}


def wmean_rep(df, y, wcol, repcols, by):
    """Weighted prevalence by group with replicate SEs."""
    d = df[(df[wcol] > 0) & df[y].notna()]
    res = {}
    for g, s in d.groupby(by):
        w = s[wcol].to_numpy(float); yy = s[y].to_numpy(float)
        m = (w * yy).sum() / w.sum()
        R = s[repcols].to_numpy(float)
        mr = (R * yy[:, None]).sum(axis=0) / R.sum(axis=0)
        res[str(g)] = {"mean": float(m), "se": float(np.sqrt(S.REP_K * ((mr - m) ** 2).sum())), "n": int(len(s))}
    return res


def holm(pvals):
    """Holm step-down adjusted p-values for a dict {name: p}."""
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m, adj, run = len(items), {}, 0.0
    for i, (k, p) in enumerate(items):
        run = max(run, min(1.0, (m - i) * p))
        adj[k] = run
    return adj


def demean(a, groups):
    """Subtract group means (absorbs fixed effects)."""
    df = pd.DataFrame(a)
    return (df - df.groupby(groups).transform("mean")).to_numpy()


def ols_fe_cluster(d, y, xs, fe=None, cluster=None, weights=None):
    """OLS of y on xs, absorbing fe (column name), CR1 standard errors clustered on `cluster`."""
    yv = d[y].to_numpy(float)[:, None]
    X = d[xs].to_numpy(float)
    if fe is not None:
        g = d[fe].to_numpy()
        yv = demean(yv, g); X = demean(X, g)
        k_fe = d[fe].nunique()
    else:
        X = np.column_stack([np.ones(len(d)), X]); k_fe = 0
    w = np.ones(len(d)) if weights is None else d[weights].to_numpy(float)
    Xw = X * w[:, None]
    XtX_inv = np.linalg.pinv(Xw.T @ X)
    b = XtX_inv @ (Xw.T @ yv)
    e = (yv - X @ b).ravel()
    cl = d[cluster].to_numpy()
    u = pd.DataFrame(Xw * e[:, None]).groupby(cl).sum().to_numpy()
    G, n, k = u.shape[0], len(d), X.shape[1] + k_fe
    V = XtX_inv @ (u.T @ u) @ XtX_inv * (G / (G - 1)) * ((n - 1) / (n - k))
    se = np.sqrt(np.diag(V))
    names = xs if fe is not None else ["const"] + xs
    out = {}
    for i, nme in enumerate(names):
        z = b[i, 0] / se[i]
        out[nme] = {"b": float(b[i, 0]), "se": float(se[i]), "p": float(2 * stats.t.sf(abs(z), G - 1)),
                    "ci": [float(b[i, 0] - stats.t.ppf(0.975, G - 1) * se[i]), float(b[i, 0] + stats.t.ppf(0.975, G - 1) * se[i])]}
    return out, {"n": n, "clusters": int(G), "fe_groups": int(k_fe)}


def wpoisson(X, y, w, iters=50):
    """Weighted Poisson regression by IRLS (log link); returns coefficients."""
    b = np.zeros(X.shape[1]); b[0] = np.log(max(np.average(y, weights=w), 1e-6))
    for _ in range(iters):
        mu = np.exp(X @ b)
        z = X @ b + (y - mu) / mu
        Wt = w * mu
        bn = np.linalg.lstsq((X * Wt[:, None]).T @ X, (X * Wt[:, None]).T @ z, rcond=None)[0]
        if np.max(np.abs(bn - b)) < 1e-9:
            return bn
        b = bn
    return b


def poisson_rep(df, y, terms, wcol, repcols, base=None, report=None):
    """Adjusted prevalence ratios (exp of Poisson coefficients) with replicate-weight SEs on the log scale."""
    d = df[(df[wcol] > 0) & df[y].notna()]
    d = d.dropna(subset=[t for t in terms if pd.api.types.is_numeric_dtype(d[t])])
    X, names = design(d, terms, base)
    yy = d[y].to_numpy(float); w = d[wcol].to_numpy(float)
    b = wpoisson(X, yy, w)
    R = d[repcols].to_numpy(float)
    B = np.array([wpoisson(X, yy, R[:, r], iters=25) for r in range(R.shape[1])])
    se = np.sqrt(S.REP_K * ((B - b) ** 2).sum(axis=0))
    out = {}
    for i, n in enumerate(names):
        if report is None or any(n.startswith(r) for r in report):
            out[n] = {"pr": float(np.exp(b[i])), "log_se": float(se[i]),
                      "ci": [float(np.exp(b[i] - 1.96 * se[i])), float(np.exp(b[i] + 1.96 * se[i]))],
                      "p": float(2 * stats.norm.sf(abs(b[i] / se[i])))}
    return out
