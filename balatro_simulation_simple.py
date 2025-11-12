import random
from collections import Counter
import math

ranks = list(range(2, 15))
suits = ['H','D','C','S']

def make_deck():
    return [(r,s) for r in ranks for s in suits]

def draw(deck, n):
    return [deck.pop() for _ in range(n)]

def evaluate_hand(hand):
    ranks_only = sorted([r for r,_ in hand])
    suits_only = [s for _,s in hand]
    counts = Counter(ranks_only)
    counts_values = sorted(counts.values(), reverse=True)
    unique_ranks = sorted(set(ranks_only))
    is_flush = len(set(suits_only))==1

    def is_consecutive(lst):
        return all(lst[i]+1==lst[i+1] for i in range(len(lst)-1))

    straight = False
    if len(unique_ranks)==5:
        if is_consecutive(unique_ranks):
            straight = True
        # Low-ace straight
        if set(unique_ranks)==set([2,3,4,5,14]):
            straight = True

    if straight and is_flush and max(ranks_only)==14:
        return 'royal_flush', 25
    if straight and is_flush:
        return 'straight_flush', 20
    if counts_values==[4,1]:
        return 'four_of_a_kind', 15
    if counts_values==[3,2]:
        return 'full_house', 12
    if is_flush:
        return 'flush', 10
    if straight:
        return 'straight', 8
    if counts_values==[3,1,1]:
        return 'three_of_a_kind', 6
    if counts_values==[2,2,1]:
        return 'two_pair', 4
    if counts_values==[2,1,1,1]:
        return 'one_pair', 2
    return 'high_card', 1

### UPDATED: Larger bonuses
jokers = {
    'Joker_Flat+2': {'type':'flat', 'value':4},      # was +2
    'Joker_Mult1.25': {'type':'mult', 'value':1.6},  # was x1.25
    'Joker_Flat+4': {'type':'flat','value':7},       # was +4
}

planets = {
    'Planet_Pair+1': {'bonus_for':'one_pair','value':2},         # was +1
    'Planet_Trips+3': {'bonus_for':'three_of_a_kind','value':5}, # was +3
}

boss_debuffs = [
    {'type':'halve_bonus'},
    {'type':'extra_target'},
]

### UPDATED: Lower difficulty targets
round_targets = [1, 2, 3, 4, 5, 6]   # was [10,12,14,16,18,20]

def apply_joker(jname, eval_name, score, debuff):
    j = jokers[jname]
    if j['type']=='flat':
        v = j['value']
        if debuff and debuff['type']=='halve_bonus':
            v = max(1, v//2)
        return score + v
    if j['type']=='mult':
        m = j['value']
        if debuff and debuff['type']=='halve_bonus':
            m = 1 + (m-1)/2
        return math.floor(score*m)
    return score

def apply_planet(pname, eval_name, score, debuff):
    p = planets[pname]
    if p['bonus_for']==eval_name:
        v = p['value']
        if debuff and debuff['type']=='halve_bonus':
            v = max(1, v//2)
        return score + v
    return score

def simulate_run():
    inventory = {'joker':[], 'planet':[]}
    for r in range(6):
        deck = make_deck()
        random.shuffle(deck)
        hand = draw(deck, 5)
        eval_name, base = evaluate_hand(hand)

        debuff = None
        if r in (2,5):
            debuff = random.choice(boss_debuffs)

        score = base
        for planet in inventory['planet']:
            score = apply_planet(planet, eval_name, score, debuff)
        # Apply all jokers (loop through the list)
        for joker in inventory['joker']:
            score = apply_joker(joker, eval_name, score, debuff)

        target = round_targets[r]
        if debuff and debuff['type']=='extra_target':
            target += 3   # slightly less punishing than +4

        if score < target:
            return False

        if r < 5:
            if random.random()<0.5:
                inventory['joker'].append(random.choice(list(jokers.keys())))  # Append instead
            else:
                inventory['planet'].append(random.choice(list(planets.keys())))  # Append instead
    return True

def run_simulations(n=200):
    wins = sum(simulate_run() for _ in range(n))
    print(f"Win rate: {wins/n:.2%} over {n} runs.")

if __name__ == '__main__':
    run_simulations()
