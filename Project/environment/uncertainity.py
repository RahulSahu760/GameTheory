# Three uncertainity - Impact (p), Threshold (delta), Timing (w)
# generate_actual_threshold()
# calc_target_succ_prob()
# generate_game_rounds()
# generate_catastrophe()

import random
import numpy as np
from environment.game import check_target_success, calc_total_contri

# Impact Uncertainity
def generate_catastrophe(state, p=None):
    target_achieved = check_target_success(state) # check if the group achieved the target
    # validation
    if p is None:
        p = state["p"]
    if p is None or not (0 <= p <= 1):
        raise ValueError("p must be between 0 and 1")

    # we validate if the catastrophe is present in the state or not, because we dont want a new random number when payoff is called multiple times for the same game
    cat = state.get("catastrophe")
    if cat is not None:
        return state["catastrophe"]

    if target_achieved == 1: # if target achieved no need to draw random number
        state["catastrophe"] = False # if target achieved we say no loss
    else:
        state["catastrophe"] = random.random() < p # if return true all players get 0, if false then players retain their endowment
    return state["catastrophe"]

# def calculate_payoffs(state, p=None):
#     loss = generate_catastrophe(state, p)
#     payoffs = []
#     players = state["players"]
#     for pl in players:
#         if loss:
#             pl["payoff"] = 0
#             payoffs.append({pl["id"]: pl["payoff"]})
#         else:
#             pl["payoff"] = pl["endowment"] - pl["cum_contri"]
#             payoffs.append({pl["id"]: pl["payoff"]})
#     return payoffs

# Threshold uncertainity

def generate_actual_threshold(state, delta=None):
    # validation
    if delta is None:
        delta = state["delta"]
    if delta is None or not (0<=delta<=1):
        raise ValueError("delta must be between 0 and 1")
    baseTarget = state["T"]
    low = round(baseTarget*(1-delta))
    high = round(baseTarget*(1+delta))
    if state.get("actual_threshold") is None:
        state["actual_threshold"] = random.randint(low, high)
    return low, high, state["actual_threshold"]

def calc_target_succ_prob(state, delta=None): 
    low, high, actualThreshold = generate_actual_threshold(state, delta)
    # validation
    if delta is None:
        delta = state["delta"]
    if delta is None or not (0<=delta<=1):
        raise ValueError("delta must be between 0 and 1")
    probSucc = 0
    _, groupTotal = calc_total_contri(state)

    if groupTotal < low:
        probSucc = 0
    elif low <= groupTotal < high:
        probSucc = (groupTotal + state["T"] * (delta - 1)) / (2 * delta * state["T"])
    else:
        probSucc = 1
    return probSucc

# def calculate_expected_payoffs(state, delta=None, p=None):
#     if p is None:
#         p = state["p"]
#     if p is None or not (0 <= p <= 1):
#         raise ValueError("p must be between 0 and 1")
    
#     P = calc_target_succ_prob(state, delta)
#     excepted_payoffs = []
#     players = state["players"]
#     for pl in players:
#         pl["expected_payoff"] = (pl["endowment"] - pl["cum_contri"]) * (P + ((1-p)*(1-P)))
#         excepted_payoffs.append({pl["id"]: pl["expected_payoff"]})        
#     return excepted_payoffs

# Timing Uncertainity

def generate_game_rounds(state, w=None):
    if w is None:
        w = state["w"]
    if w is None:
        w = 0 # exactly R rounds
    if w is None or not (0 <= w < 1):
        raise ValueError(f"w must be between 0 and 1")

    if state.get("R_actual") is None:
        R0 = state["R"] - 1/(1-w)+1
        G = np.random.geometric(1-w)-1
        rounds = round(G+R0) # making it whole number
        state["R_actual"] = int(max(1, min(rounds, state["R_max"]))) # for large value of w, R0 goes negative so we add a floor of 1

    return state["R_actual"]

