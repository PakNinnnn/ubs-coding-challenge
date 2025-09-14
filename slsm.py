import json
import collections

def move_forward(s, D, N):
    new_s = s + D
    if new_s > N:
        new_s = 2 * N - new_s
    return new_s

def resolve_sl(s, sl):
    while s in sl:
        s = sl[s]
    return s

def get_outcomes(s, sl, smoke_set, mirror_set, N):
    outcomes = []
    for first_roll in range(1, 7):
        seq = [first_roll]
        pos = move_forward(s, first_roll, N)
        pos_after_sl = resolve_sl(pos, sl)
        visited = {s, pos, pos_after_sl}
        used = 1
        if pos_after_sl not in smoke_set and pos_after_sl not in mirror_set:
            outcomes.append((pos_after_sl, used, seq, visited))
            continue
        queue = collections.deque([(pos_after_sl, used, seq, visited)])
        while queue:
            curr_pos, curr_used, curr_seq, curr_visited = queue.popleft()
            if curr_used > 20:
                continue
            for roll in range(1, 7):
                new_seq = curr_seq + [roll]
                new_used = curr_used + 1
                if curr_pos in smoke_set:
                    temp = max(1, curr_pos - roll)
                else:
                    temp = move_forward(curr_pos, roll, N)
                new_visited = curr_visited.copy()
                new_visited.add(temp)
                temp_sl = resolve_sl(temp, sl)
                new_visited.add(temp_sl)
                if temp_sl not in smoke_set and temp_sl not in mirror_set:
                    outcomes.append((temp_sl, new_used, new_seq, new_visited))
                else:
                    queue.append((temp_sl, new_used, new_seq, new_visited))
    return outcomes

def get_best_stay(outcomes, s, unique_squares):
    stay_out = [(len(v - unique_squares), u, seq, p, v) for p, u, seq, v in outcomes if p == s]
    if not stay_out:
        return None
    best = min(stay_out, key=lambda x: (x[0], x[1]))
    return best[3], best[1], best[2], best[4]

def get_best_max(outcomes, N, unique_squares):
    cands = [(len(v - unique_squares), u, p, seq, v) for p, u, seq, v in outcomes]
    best = max(cands, key=lambda x: (x[2], -x[0], -x[1]))
    return best[2], best[1], best[3], best[4]

def get_best_stall(outcomes, N, unique_squares):
    cands = [(len(v - unique_squares), u, p, seq, v) for p, u, seq, v in outcomes if p < N]
    if not cands:
        return None
    best = max(cands, key=lambda x: (x[2], -x[0], -x[1]))
    return best[2], best[1], best[3], best[4]

def get_best_for_win(outcomes, N, unique_squares):
    cands = [(len(v - unique_squares), u, p, seq, v) for p, u, seq, v in outcomes if p == N]
    if not cands:
        return None
    best = min(cands, key=lambda x: (x[0], x[1]))
    return best[2], best[1], best[3], best[4]

def slsm(data):
    boardSize = data['boardSize']
    players = data['players']
    jumps = data['jumps']
    sl = {}
    smoke = set()
    mirror = set()
    for jump in jumps:
        a, b = jump.split(':')
        a = int(a)
        b = int(b)
        if a != 0 and b != 0:
            sl[a] = b
        elif b == 0:
            smoke.add(a)
        elif a == 0:
            mirror.add(b)
    
    N = boardSize
    P = players
    pos = [1] * P
    unique_squares = {1}
    next_player = 0
    rolls_list = []
    
    while True:
        print("current pos: ", pos, flush=True)
        s = pos[next_player]
        outcomes = get_outcomes(s, sl, smoke, mirror, N)
        win_possible = any(p == N for p, _, _, _ in outcomes)
        max_p = max((p for p, _, _, _ in outcomes), default=s)
        
        if next_player == P - 1:
            res = get_best_for_win(outcomes, N, unique_squares)
            if res:
                p, used, seq, vis = res
                rolls_list.extend(seq)
                pos[next_player] = p
                unique_squares.update(vis)
                break
            else:
                p, used, seq, vis = get_best_max(outcomes, N, unique_squares)
                rolls_list.extend(seq)
                pos[next_player] = p
                unique_squares.update(vis)
        else:
            res = get_best_stay(outcomes, s, unique_squares)
            if res:
                p, used, seq, vis = res
                rolls_list.extend(seq)
                pos[next_player] = p
                unique_squares.update(vis)
            else:
                if win_possible:
                    res = get_best_stall(outcomes, N, unique_squares)
                else:
                    res = get_best_max(outcomes, N, unique_squares)
                p, used, seq, vis = res
                rolls_list.extend(seq)
                pos[next_player] = p
                unique_squares.update(vis)
        next_player = (next_player + 1) % P
    return rolls_list