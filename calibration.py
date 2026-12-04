"""Exact minimax placement of a small number of background calibrations."""
from fractions import Fraction as Q


def exact(v):
    if not isinstance(v, (int, str, Q)) or isinstance(v, bool):
        raise TypeError("Use int, decimal string, or Fraction")
    return Q(v)


def rows(data):
    return [tuple(map(exact, row)) for row in data]


def design(samples, candidates, k, drift):
    """Return (worst_case_half_width, candidate_indices), at most k visits.

    Samples are (time, nonnegative_weight); candidates are (time, error_radius).
    The output indices refer to the original candidates.
    """
    s, c, K = sorted(rows(samples)), rows(candidates), exact(drift)
    if type(k) is not int or k < 1 or not c or K < 0 or any(v < 0 for _, v in s+c):
        raise ValueError("Need positive visit budget, candidates and nonnegative inputs")
    n = len(s)
    if not n:
        return Q(0), ()
    # Prefix sums of assignment cost for each possible instrument visit.
    prefixes = []
    for a, e in c:
        p = [Q(0)]
        for t, w in s:
            p.append(p[-1] + w*(e + K*abs(t-a)))
        prefixes.append(p)
    block = {}
    for i in range(n):
        for j in range(i+1, n+1):
            block[i, j] = min((p[j]-p[i], z) for z, p in enumerate(prefixes))
    prev = {0: (Q(0), ())}
    for _ in range(min(k, n, len(c))):
        nxt = dict(prev)
        for i, (base, path) in prev.items():
            for j in range(i+1, n+1):
                v, z = block[i, j]
                proposal = (base+v, tuple(sorted(set(path+(z,)))))
                # Equal scores need no particular tie-break (any witness works).
                if j not in nxt or proposal[0] < nxt[j][0]:
                    nxt[j] = proposal
        prev = nxt
    return prev[n]


def reading_bounds(samples, readings, drift):
    """Sharp weighted bounds for fixed readings (time, center, radius)."""
    s, r, K = rows(samples), rows(readings), exact(drift)
    if not r or K < 0 or any(w < 0 for _, w in s) or any(e < 0 for _, _, e in r):
        raise ValueError("Need a reading and nonnegative weights, radii, drift")
    if any(y-e > z+f+K*abs(a-b) for a,y,e in r for b,z,f in r):
        raise ValueError("Incompatible readings under the asserted drift bound")
    lower = sum((w*max(y-e-K*abs(t-a) for a,y,e in r) for t,w in s), Q(0))
    upper = sum((w*min(y+e+K*abs(t-a) for a,y,e in r) for t,w in s), Q(0))
    return lower, upper


SAMPLES = [(0,4), (2,1), (9,1), (10,4)]
CANDIDATES = [(0,2), (5,0), (10,2)]

if __name__ == "__main__":
    for k in (1,2,3):
        half, ids = design(SAMPLES, CANDIDATES, k, 1)
        lower, upper = reading_bounds(SAMPLES, [(CANDIDATES[i][0], 420, CANDIDATES[i][1])
                                                for i in ids], 1)
        print(f"Budget {k}: hours {tuple(CANDIDATES[i][0] for i in ids)}; "
              f"worst half-width {half}; equal-420-reading interval [{lower}, {upper}]; "
              f"clears floor 4170: {lower > 4170}")
