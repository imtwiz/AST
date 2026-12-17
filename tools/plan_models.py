"""Assign a model (person) and a product-shot photo to every tee.

Output models.json: {slug: {"k": person key, "m": Printful style, "s": shot}}
slug = title lowercased, apostrophes dropped, other non-alphanumerics -> '-'.
The website and the Shopify theme use "k" so the same person never shows
twice on one page (a repeat shows the product shot instead).
"""
import json, re, sys

G = {'OLD': ['mens4'], 'M1': ['mens_5'], 'M2': ['mens_lifestyle_4'], 'M3': ['mens_lifestyle_5', 'mens_lifestyle_6'],
     'M4': ['onman'], 'M5': ['onman_2'], 'M6': ['onman_3'], 'M7': ['onman_lifestyle'], 'M8': ['onman_lifestyle_2', 'onman_lifestyle_3'],
     'W1': ['onwoman_2', 'onwoman_lifestyle', 'onwoman_lifestyle_2'], 'W2': ['onwoman_3'], 'W3': ['onwoman_4'],
     'W4': ['onwoman_lifestyle_3'], 'W5': ['womens5'], 'W6': ['womens_lifestyle_4'], 'W7': ['multiple_product']}
MEN = ['M1', 'M2', 'M3', 'M4', 'M5', 'M6', 'M7', 'M8']
WOM = ['W1', 'W2', 'W3', 'W4', 'W5', 'W6', 'W7']
SEAS = {'val': ['valentines_day/front'], 'xmas': ['christmas/light/front', 'christmas/wood/front'],
        'hal': ['halloween/front_1', 'halloween/front_2'], 'rwb': ['red-white-blue/front'], 'spr': ['spring-summer/front']}
GEN = ['ghost/front', 'flat/front', 'folded/front', 'ghost2/front', 'onhanger/front', 'flat2/front', 'wrinkled/front', 'ghost3/front', 'flat_lifestyle/front']


def slug(t):
    t = re.sub(r"['\u2019]", '', t.lower())
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')


def aud(t):
    t = t.lower()
    if re.search(r"women'?s relaxed|\bhat\b", t): return 'SKIP'
    if re.search(r'\bmy (dad|mom) is\b', t): return 'A'
    if re.search(r'\b(retired|retiree|retirement)\b', t): return 'OLD'
    if re.search(r'got her six|ctrl\+c|wife outranks|husband|brother|\bson\b', t): return 'M'
    if re.search(r'\b(mom|mother|mama|wife|grandma|sister|girlfriend|daughter|aunt|heart belongs|in love with|ctrl\+v|got his six|his battle buddy|her battle buddy)\b', t): return 'W'
    if re.search(r'\b(dad|father|grandpa|papa|old salt|vietnam veteran|fair winds)\b', t): return 'OLD'
    return 'A'


def cat(t):
    t = t.lower()
    for k, rx in [('val', r'valentine'), ('xmas', r'christmas|santa|xmas|ugly sweater|holiday'), ('hal', r'halloween'),
                  ('rwb', r'fourth of july|4th of july|independence|memorial|veterans day|patriotic'),
                  ('spr', r"easter|mother'?s day|father'?s day|fishing|spring|summer"), ('thx', r'thanksgiving'),
                  ('ny', r'new year|2027'), ('stp', r'patrick|irish|shamrock'), ('bday', r'birthday')]:
        if re.search(rx, t): return k
    return 'gen'


def main():
    titles = [l.strip() for l in open('existing_titles.txt') if l.strip()]
    seen = {slug(t) for t in titles}
    extra = [l.strip() for l in open('extra_titles.txt') if l.strip()]
    for m in [{'title': x} for x in extra] + json.load(open('holiday_meta.json')):
        if slug(m['title']) not in seen:
            titles.append(m['title']); seen.add(slug(m['title']))
    use, cuse, gi, si, out = {}, {}, {}, {}, {}
    for t in titles:
        a, c, s = aud(t), cat(t), slug(t)
        if a == 'SKIP' or s in out: continue
        pool = ['OLD'] if a == 'OLD' else MEN if a == 'M' else WOM if a == 'W' else MEN + WOM
        cu = cuse.setdefault(c, {})
        k = sorted(pool, key=lambda x: (cu.get(x, 0), use.get(x, 0)))[0]  # stable: ties keep pool order
        cu[k] = cu.get(k, 0) + 1; use[k] = use.get(k, 0) + 1
        gi[k] = gi.get(k, 0) + 1; st = G[k][gi[k] % len(G[k])]
        si[c] = n = si.get(c, 0) + 1
        se = SEAS.get(c)
        shot = se[(n >> 1) % len(se)] if se and n % 2 == 1 else GEN[(n + len(c)) % len(GEN)]
        out[s] = {'k': k, 'm': st, 's': shot}
    json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else 'models.json', 'w'), separators=(',', ':'))
    print(len(out), {k: v for k, v in sorted(use.items())})


main()
