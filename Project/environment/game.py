# initialize_game()
# initialize_players()
# play_round()
# play_game()
# calculate_total_contributions()
# check_target_success() 

# Params:
# N = Number of players in a group
# E = Initial Endowment per player
# R = Number of Rounds
# A = Available actions
# T = Collective target
# sigma = game difficulty
# p = probability of losing after failure
# del = Threshold uncertainity
# w = Timing Uncertanity
# Rman = Maximum number of rounds
import math
import uuid

def initialize_players(N, E):
    players = []
    for _ in range(N):
        players.append({"id":uuid.uuid4().hex[:8], "endowment":E, "cum_contri":0, "contri_each_round":[], "payoff":None, "expected_payoff":None }) # (short unique id, edowment, cumulative contribution -> 0 at the start, contribution each round, payoff)
    return players

def initialize_game(agents, E=20, R=10, A=[0,1,2], sigma=0.5, p=None, delta=None, w=None, Rmax = 50):
    N = len(agents)
    T = sigma*E*N # collective target
    F = T/N # Fair contribution per player
    M = math.ceil(sigma*N) # minimum number of full endowment
    players = initialize_players_from_agents(agents, E)
    return {"N": N, "E": E, "R": R, "A": A, "sigma": sigma, "p": p, "delta": delta, "w": w, "R_max": Rmax, "T": T, "F": F, "M": M, "players": players, "current_round":0, "round_totals":[], "catastrophe":None, "actual_threshold":None, "R_actual":None} # we keep track of the rounds and the totals of that round

def initialize_players_from_agents(agents, E): # helper fuction
    players = []
    for a in agents:
        players.append({"id": a["id"], "agent":a, "endowment": E, "cum_contri": 0, "contri_each_round": [], "payoff": None, "expected_payoff": None}) # agent: a is used to preserve the agent's data from RL implmentation
    return players

def play_round(state, A): # Here A = actions and we are passing the list of actions that the players played for the round
    players = state["players"] # getting the state from the game which we initialized
    # if R_actual is available then use that else use R
    s = 0
    if state.get("R_actual") is not None:
        s = state["R_actual"]
    else:
        s = state["R"]
    # validation
    if state["current_round"]>=s:
        raise ValueError("The game is already over")
    if len(A)!=len(players):
        raise ValueError("One action per player required")

    for p, a in zip(players, A):
        if a not in state["A"]:
            raise ValueError(f"Action {a} is not present")
        if (p["cum_contri"]+a) > (p["endowment"]):
            raise ValueError(f"Player {p['id']} exceeds their endowment")

    # record the contributions
    for p, a in zip(players, A):
        p["cum_contri"] += a
        p["contri_each_round"].append(a)

    g = sum(A)
    state["round_totals"].append(g)
    state["current_round"] += 1
    return g
        

def calc_total_contri(state):
    players = state["players"]
    players_cum_contri = []
    for p in players:
        players_cum_contri.append({p["id"]:p["cum_contri"]})
    group_total = sum(state["round_totals"]) # total contribution for all the rounds
    return players_cum_contri, group_total

def check_target_success(state):
    s = 0
    if state.get("R_actual") is not None:
        s = state["R_actual"]
    else:
        s = state["R"]
    # validation
    if state["current_round"] < s:
        raise ValueError("The game is not finished yet")
    target = state["T"]
    _, gT = calc_total_contri(state)
    # check
    if gT >= target:
        return 1
    else:
        return 0