import heapq
import math

def princess_diaries(data):
    tasks_data = data['tasks']
    subway_data = data['subway']
    starting_station = data['starting_station']
    
    stations_set = set()
    stations_set.add(starting_station)
    tasks = []
    for task in tasks_data:
        stations_set.add(task['station'])
        tasks.append((task['name'], task['station'], task['score'], task['start'], task['end']))
    
    all_stations = set()
    for conn in subway_data:
        u, v = conn['connection']
        all_stations.add(u)
        all_stations.add(v)
    for task in tasks:
        all_stations.add(task[1])
    all_stations.add(starting_station)
    n_stations = max(all_stations) + 1
    
    adj = [[] for _ in range(n_stations)]
    for conn in subway_data:
        u, v = conn['connection']
        fee = conn['fee']
        adj[u].append((v, fee))
        adj[v].append((u, fee))
        
    relevant_stations = sorted(stations_set)
    mapping = {}
    for idx, station in enumerate(relevant_stations):
        mapping[station] = idx
        
    num_relevant = len(relevant_stations)
    D = [[0] * num_relevant for _ in range(num_relevant)]
    
    for u in relevant_stations:
        dist = [math.inf] * n_stations
        dist[u] = 0
        heap = [(0, u)]
        while heap:
            d, node = heapq.heappop(heap)
            if d != dist[node]:
                continue
            for neighbor, cost in adj[node]:
                new_d = d + cost
                if new_d < dist[neighbor]:
                    dist[neighbor] = new_d
                    heapq.heappush(heap, (new_d, neighbor))
        for v in relevant_stations:
            D[mapping[u]][mapping[v]] = dist[v]
            
    tasks_sorted = sorted(tasks, key=lambda x: x[4])
    n = len(tasks_sorted)
    
    dp_score = [0] * (n+1)
    dp_cost = [math.inf] * (n+1)
    dp_prev = [-1] * (n+1)
    
    for i in range(1, n+1):
        name_i, s_i, w_i, start_i, end_i = tasks_sorted[i-1]
        s_i_idx = mapping[s_i]
        
        best_score = w_i
        best_cost = D[mapping[starting_station]][s_i_idx] + D[s_i_idx][mapping[starting_station]]
        best_prev = -1
        
        for j in range(1, i):
            name_j, s_j, w_j, start_j, end_j = tasks_sorted[j-1]
            if end_j <= start_i:
                s_j_idx = mapping[s_j]
                new_score = dp_score[j] + w_i
                new_cost = dp_cost[j] - D[s_j_idx][mapping[starting_station]] + D[s_j_idx][s_i_idx] + D[s_i_idx][mapping[starting_station]]
                if new_score > best_score:
                    best_score = new_score
                    best_cost = new_cost
                    best_prev = j
                elif new_score == best_score and new_cost < best_cost:
                    best_cost = new_cost
                    best_prev = j
                    
        dp_score[i] = best_score
        dp_cost[i] = best_cost
        dp_prev[i] = best_prev
        
    best_index = 0
    best_score_overall = 0
    best_cost_overall = math.inf
    for i in range(1, n+1):
        if dp_score[i] > best_score_overall:
            best_score_overall = dp_score[i]
            best_cost_overall = dp_cost[i]
            best_index = i
        elif dp_score[i] == best_score_overall and dp_cost[i] < best_cost_overall:
            best_cost_overall = dp_cost[i]
            best_index = i
            
    schedule_names = []
    index = best_index
    while index != -1:
        task_name = tasks_sorted[index-1][0]
        schedule_names.append(task_name)
        index = dp_prev[index]
        
    schedule_names.reverse()
    
    # print(f"Transport fee: {best_cost_overall}")
    # print(f"Schedule: {schedule_names}")
    
    return {
        "max_score": best_score_overall,
        "min_fee": best_cost_overall,
        "schedule": schedule_names
    }