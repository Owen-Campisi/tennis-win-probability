"""Step 1: one tennis service game as a Markov chain."""

import numpy as np

# Scores are (server points, returner points): 0, 1, 2, 3 = 0, 15, 30, 40.
# (3, 3) is deuce. Advantage gets its own two states.
TRANSIENT = [(s, r) for s in range(4) for r in range(4)] + ["AD_SERVER", "AD_RETURNER"]
ABSORBING = ["HOLD", "BREAK"]

T_INDEX = {state: i for i, state in enumerate(TRANSIENT)}
A_INDEX = {state: i for i, state in enumerate(ABSORBING)}


def next_state(state, server_wins_point):
    """Return the score after one more point."""
    if state == "AD_SERVER":
        if server_wins_point:
            return "HOLD"
        else:
            return (3, 3)

    # TODO 1: write AD_RETURNER here, then deuce, then normal scores.
    if state == "AD_RETURNER":
        if server_wins_point:
            return (3, 3)
        else:
            return "BREAK"
    if state == (3, 3):
        if server_wins_point:
            return "AD_SERVER"
        else:
            return "AD_RETURNER"
    s, r = state
    if server_wins_point:
        if s == 3:
            return "HOLD"
        else:
            return (s + 1, r)
    else:
        if r == 3:
            return "BREAK"
        else:
            return (s, r + 1)

def build_matrices(p):
    q = 1 - p
    """Return Q and R when the server wins each point with probability p."""
    Q = np.zeros((len(TRANSIENT), len(TRANSIENT)))
    R = np.zeros((len(TRANSIENT), len(ABSORBING)))
    
    for state, i in T_INDEX.items():
        new = next_state(state, True)
        if new in A_INDEX:
            R[i, A_INDEX[new]] += p
        else:
            Q[i, T_INDEX[new]] += p
    for state, i in T_INDEX.items():
        new = next_state(state, False)
        if new in A_INDEX:
            R[i, A_INDEX[new]] += q
        else:
            Q[i, T_INDEX[new]] += q
    return Q, R


def solve_game(p):
    """Return (hold probability, expected points left) for every live score."""
    Q, R = build_matrices(p)
    I = np.eye(18)
    N = np.linalg.inv(I - Q)
    absorb = N @ R
    points = N.sum(axis=1)
    hold = {s: absorb[i, A_INDEX["HOLD"]] for s, i in T_INDEX.items()}
    left = {s: points[i] for s, i in T_INDEX.items()}
    return hold, left


def simulate_hold(p, n_games=100_000, seed=0):
    """Estimate the hold probability by playing random games."""
    rng = np.random.default_rng(seed)
    holds = 0
    for _ in range(n_games):
        state = (0, 0)
        while state not in A_INDEX:
            state = next_state(state, rng.random() < p)
        holds += state == "HOLD"
    return holds / n_games


def check(name, actual, expected, tol):
    ok = abs(actual - expected) <= tol
    print(f"{'PASS' if ok else 'FAIL'}  {name}: got {actual:.4f}, expected {expected:.4f}")


if __name__ == "__main__":
    Q, R = build_matrices(0.62)
    row_sums = Q.sum(axis=1) + R.sum(axis=1)
    check("largest error in row sums", np.abs(row_sums - 1).max(), 0, 1e-12)

    hold, left = solve_game(0.50)
    check("hold from 0-0, p=0.50", hold[(0, 0)], 0.5, 1e-9)
    check("expected points, p=0.50", left[(0, 0)], 6.75, 1e-9)

    p, q = 0.62, 0.38
    hold, left = solve_game(p)
    check("hold from deuce, p=0.62", hold[(3, 3)], p**2 / (p**2 + q**2), 1e-9)
    check("hold from 0-0, p=0.62", hold[(0, 0)], 0.776, 5e-4)
    check("simulation vs matrix, p=0.62", simulate_hold(p), hold[(0, 0)], 0.006)