from environment.uncertainity import generate_catastrophe, calc_target_succ_prob

def calculate_payoffs(state, p=None):
    loss = generate_catastrophe(state, p)
    payoffs = []
    players = state["players"]
    for pl in players:
        if loss:
            pl["payoff"] = 0
            payoffs.append({pl["id"]: pl["payoff"]})
        else:
            pl["payoff"] = pl["endowment"] - pl["cum_contri"]
            payoffs.append({pl["id"]: pl["payoff"]})
    return payoffs


def calculate_expected_payoffs(state, delta=None, p=None):
    if p is None:
        p = state["p"]
    if p is None or not (0 <= p <= 1):
        raise ValueError("p must be between 0 and 1")
    
    P = calc_target_succ_prob(state, delta)
    excepted_payoffs = []
    players = state["players"]
    for pl in players:
        pl["expected_payoff"] = (pl["endowment"] - pl["cum_contri"]) * (P + ((1-p)*(1-P)))
        excepted_payoffs.append({pl["id"]: pl["expected_payoff"]})        
    return excepted_payoffs
