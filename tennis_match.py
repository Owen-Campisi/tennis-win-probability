from functools import lru_cache
@lru_cache(maxsize=None)
def game(p, s=0, r=0):
    """Chance the server holds from s-r points."""
    q = 1 - p
    if s == 3 and r == 3:
        return p**2 / (p**2 + q**2)
    if s == 4:
        return 1
    if r == 4:
        return 0
    return p * game(p, s + 1, r) + q * game(p, s, r + 1)


print(game(0.62))
@lru_cache(maxsize=None)
def tiebreak(pa, pb, a=0, b=0):
    """Chance A wins the tiebreak from a-b points, if A served first."""
    if a == 6 and b == 6:
        x = pa * (1 - pb)
        y = (1 - pa) * pb
        return x / (x + y)
    if a == 7:
        return 1
    if b == 7:
        return 0

    n = (a + b) % 4
    if n == 0 or n == 3:
        w = pa
    else:
        w = 1 - pb
    return w * tiebreak(pa, pb, a + 1, b) + (1 - w) * tiebreak(pa, pb, a, b + 1)


print(tiebreak(0.62, 0.62))
print(tiebreak(0.65, 0.62))
@lru_cache(maxsize=None)
def set_win(pa, pb, ga=0, gb=0, a_serves=True):
    """Chance A wins the set from ga-gb games."""
    if ga == 6 and gb == 6:
        return tiebreak(pa, pb)
    if ga == 7 or (ga == 6 and gb <= 4):
        return 1
    if gb == 7 or (gb == 6 and ga <= 4):
        return 0

    if a_serves:
        w = game(pa)
    else:
        w = 1 - game(pb)
    return w * set_win(pa, pb, ga + 1, gb, not a_serves) + (1 - w) * set_win(pa, pb, ga, gb + 1, not a_serves)


print(set_win(0.62, 0.62))
print(set_win(0.65, 0.62))

def match_win(pa, pb, sa=0, sb=0, need = 2):
    """Chance A wins the match"""
    if sa == need:
        return 1
    if sb == need:
        return 0
    w = set_win(pa,pb) 
    return  w* match_win(pa, pb, sa + 1, sb, need) + (1-w) * match_win(pa, pb, sa, sb + 1, need)

print(match_win(0.65, 0.62))
print(match_win(0.65, 0.62, need=3))