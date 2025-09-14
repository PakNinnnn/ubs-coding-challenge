from flask import Flask, request, current_app
import collections


game_states = {}

def initialize_game(test_case):
    game_id = test_case['game_id']
    crows_list = test_case['crows']
    num_of_walls = test_case['num_of_walls']
    L = test_case['length_of_grid']
    grid = [['?' for _ in range(L)] for _ in range(L)]
    crows = {}
    for crow in crows_list:
        cid = crow['id']
        x = crow['x']
        y = crow['y']
        crows[cid] = (x, y)
        grid[y][x] = '_'
    return {
        'grid': grid,
        'crows': crows,
        'num_walls': num_of_walls,
        'L': L
    }
    

def has_unknown_in_5x5(grid, x, y, L):
    for i in range(max(0, y-2), min(L, y+3)):
        for j in range(max(0, x-2), min(L, x+3)):
            if grid[i][j] == '?':
                return True
    return False

def find_nearest_target(grid, start, L):
    visited = set()
    queue = collections.deque()
    queue.append((start[0], start[1], 0))
    visited.add((start[0], start[1]))
    while queue:
        x, y, dist = queue.popleft()
        if has_unknown_in_5x5(grid, x, y, L):
            return (x, y, dist)
        for dx, dy in [(0,1), (0,-1), (1,0), (-1,0)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < L and 0 <= ny < L and grid[ny][nx] == '_' and (nx, ny) not in visited:
                visited.add((nx, ny))
                queue.append((nx, ny, dist+1))
    return None

def get_next_move(grid, start, target, L):
    parent = {}
    queue = collections.deque()
    queue.append(start)
    parent[start] = None
    found = False
    while queue:
        x, y = queue.popleft()
        if (x, y) == target:
            found = True
            break
        for dx, dy in [(0,1), (0,-1), (1,0), (-1,0)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < L and 0 <= ny < L and grid[ny][nx] == '_' and (nx, ny) not in parent:
                parent[(nx, ny)] = (x, y)
                queue.append((nx, ny))
    if not found:
        return None
    current = target
    path = []
    while current != start:
        path.append(current)
        current = parent[current]
    path.reverse()
    first_step = path[0]
    sx, sy = start
    fx, fy = first_step
    if fx == sx + 1:
        return 'E'
    elif fx == sx - 1:
        return 'W'
    elif fy == sy + 1:
        return 'S'
    elif fy == sy - 1:
        return 'N'
    return None

def get_direction_towards_target(current, target, grid, L):
    x, y = current
    tx, ty = target
    best_dir = None
    min_dist = float('inf')
    for dx, dy, dir in [(0, -1, 'N'), (0, 1, 'S'), (1, 0, 'E'), (-1, 0, 'W')]:
        nx, ny = x + dx, y + dy
        if 0 <= nx < L and 0 <= ny < L and grid[ny][nx] != 'W':
            dist = abs(nx - tx) + abs(ny - ty)
            if dist < min_dist:
                min_dist = dist
                best_dir = dir
    return best_dir

def fog_of_wall(data):    
    challenger_id = data['challenger_id']
    game_id = data['game_id']
    key = (challenger_id, game_id)

    if 'test_case' in data:
        test_case = data['test_case']
        state = initialize_game(test_case)
        game_states[key] = state
        
        cache = current_app.extensions['cache']
        game_id = data['game_id']
        key = f"fogofwar_{game_id}"
        cache.set(key, state, timeout=30)
    else:
        state = game_states.get(key)
        if state is None:
            return {'error': 'Game state not found'}, 400
        previous_action = data['previous_action']
        action_type = previous_action['your_action']
        crow_id = previous_action['crow_id']
        grid = state['grid']
        crows = state['crows']
        L = state['L']
        if action_type == 'move':
            direction = previous_action['direction']
            move_result = previous_action['move_result']
            new_x, new_y = move_result
            old_x, old_y = crows[crow_id]
            if new_x == old_x and new_y == old_y:
                if direction == 'N':
                    wx, wy = old_x, old_y - 1
                elif direction == 'S':
                    wx, wy = old_x, old_y + 1
                elif direction == 'E':
                    wx, wy = old_x + 1, old_y
                elif direction == 'W':
                    wx, wy = old_x - 1, old_y
                if 0 <= wx < L and 0 <= wy < L:
                    grid[wy][wx] = 'W'
            else:
                if grid[new_y][new_x] == '?':
                    grid[new_y][new_x] = '_'
                crows[crow_id] = (new_x, new_y)
        elif action_type == 'scan':
            scan_result = previous_action['scan_result']
            crow_x, crow_y = crows[crow_id]
            for i in range(5):
                for j in range(5):
                    abs_x = crow_x + (j - 2)
                    abs_y = crow_y + (i - 2)
                    if 0 <= abs_x < L and 0 <= abs_y < L:
                        val = scan_result[i][j]
                        if val == 'W' or val == '_' or val == 'C':
                            grid[abs_y][abs_x] = val if val != 'C' else '_'

    state = game_states[key]
    grid = state['grid']
    crows = state['crows']
    num_walls = state['num_walls']
    L = state['L']

    discovered_walls = 0
    for i in range(L):
        for j in range(L):
            if grid[i][j] == 'W':
                discovered_walls += 1

    if discovered_walls == num_walls:
        walls_list = []
        for y in range(L):
            for x in range(L):
                if grid[y][x] == 'W':
                    walls_list.append(f"{x}-{y}")
        return {
            'challenger_id': challenger_id,
            'game_id': game_id,
            'action_type': 'submit',
            'submission': walls_list
        }

    for crow_id, pos in crows.items():
        x, y = pos
        if has_unknown_in_5x5(grid, x, y, L):
            return {
                'challenger_id': challenger_id,
                'game_id': game_id,
                'crow_id': crow_id,
                'action_type': 'scan'
            }

    best_crow_id = None
    best_target = None
    best_dist = float('inf')
    for crow_id, pos in crows.items():
        target_info = find_nearest_target(grid, pos, L)
        if target_info is None:
            continue
        tx, ty, dist = target_info
        if dist < best_dist:
            best_dist = dist
            best_target = (tx, ty)
            best_crow_id = crow_id

    if best_crow_id is None:
        walls_list = []
        for y in range(L):
            for x in range(L):
                if grid[y][x] == 'W':
                    walls_list.append(f"{x}-{y}")
        return {
            'challenger_id': challenger_id,
            'game_id': game_id,
            'action_type': 'submit',
            'submission': walls_list
        }

    current_pos = crows[best_crow_id]
    direction = get_next_move(grid, current_pos, best_target, L)
    if direction is None:
        direction = get_direction_towards_target(current_pos, best_target, grid, L)
        if direction is None:
            walls_list = []
            for y in range(L):
                for x in range(L):
                    if grid[y][x] == 'W':
                        walls_list.append(f"{x}-{y}")
            return {
                'challenger_id': challenger_id,
                'game_id': game_id,
                'action_type': 'submit',
                'submission': walls_list
            }

    return {
        'challenger_id': challenger_id,
        'game_id': game_id,
        'crow_id': best_crow_id,
        'action_type': 'move',
        'direction': direction
    }


# def fog_of_wall(data, current_app, cache):
#     challenger_id = data['challenger_id']
#     game_id = data['game_id']
#     test_case = data.get('test_case', None)
#     previous_action = data.get('previous_action', None)
#     key = f"{challenger_id}_{game_id}"

#     # Initialize cache if not already done (should be done in app setup)
#     if not hasattr(current_app, 'cache_initialized'):
#         cache.init_app(current_app)
#         current_app.cache_initialized = True

#     # Load or initialize state
#     state = cache.get(key)
#     if state is None or test_case is not None:
#         # New game or reset
#         crows = test_case['crows'] if test_case else []
#         num_of_walls = test_case['num_of_walls'] if test_case else 0
#         length_of_grid = test_case['length_of_grid'] if test_case else 0
#         castle = [["_"] * length_of_grid for _ in range(length_of_grid)] if length_of_grid else []
#         crows_map = {}
#         for crow in crows:
#             x = crow["x"]
#             y = crow["y"]
#             castle[x][y] = "C"
#             crows_map[crow["id"]] = [x, y]
#         state = {
#             "castle": castle,
#             "crows": crows_map,
#             "num_of_walls": num_of_walls,
#             "uncovered_walls": 0,
#             "walls_pos": set(),
#         }
#         cache.set(key, state, timeout=30)

#     castle = state["castle"]
#     crows = state["crows"]
#     num_of_walls = state["num_of_walls"]
#     uncovered_walls = state["uncovered_walls"]
#     walls_pos = state["walls_pos"]

#     if previous_action is not None:
#         your_action = previous_action['your_action']
#         if your_action == 'move':
#             direction = previous_action['direction']
#             crow_id = previous_action['crow_id']
#             move_result = previous_action['move_result']

#             crow_current_pos = crows[crow_id]
#             # crow_current_pos is a list [x, y]
#             if move_result[0] == crow_current_pos[0] and move_result[1] == crow_current_pos[1]:
#                 # Move failed, mark as wall
#                 if direction == "N":
#                     if castle[crow_current_pos[0]][crow_current_pos[1] - 1] != "W":
#                         castle[crow_current_pos[0]][crow_current_pos[1] - 1] = "W"
#                         uncovered_walls += 1
#                         walls_pos.add(f"{crow_current_pos[0]}-{crow_current_pos[1] - 1}")
#                 elif direction == "S":
#                     if castle[crow_current_pos[0]][crow_current_pos[1] + 1] != "W":
#                         castle[crow_current_pos[0]][crow_current_pos[1] + 1] = "W"
#                         uncovered_walls += 1
#                         walls_pos.add(f"{crow_current_pos[0]}-{crow_current_pos[1] + 1}")
#                 elif direction == "E":
#                     if castle[crow_current_pos[0] + 1][crow_current_pos[1]] != "W":
#                         castle[crow_current_pos[0] + 1][crow_current_pos[1]] = "W"
#                         uncovered_walls += 1
#                         walls_pos.add(f"{crow_current_pos[0] + 1}-{crow_current_pos[1]}")
#                 elif direction == "W":
#                     if castle[crow_current_pos[0] - 1][crow_current_pos[1]] != "W":
#                         castle[crow_current_pos[0] - 1][crow_current_pos[1]] = "W"
#                         uncovered_walls += 1
#                         walls_pos.add(f"{crow_current_pos[0] - 1}-{crow_current_pos[1]}")

#             else:
#                 # Update crow position
#                 castle[crow_current_pos[0]][crow_current_pos[1]] = "_"
#                 crow_current_pos[0] = move_result[0]
#                 crow_current_pos[1] = move_result[1]
#                 castle[crow_current_pos[0]][crow_current_pos[1]] = "C"
#                 crows[crow_id] = crow_current_pos

#             # Save updated state
#             state.update({
#                 "castle": castle,
#                 "crows": crows,
#                 "uncovered_walls": uncovered_walls,
#                 "walls_pos": walls_pos,
#             })
#             cache.set(key, state, timeout=30)

#             return {
#                 "challenger_id": challenger_id,
#                 "game_id": game_id,
#                 "crow_id": crow_id,
#                 "action_type": "move",
#                 "direction": direction,
#             }

#         elif your_action == 'scan':
#             scan_result = previous_action['scan_result']
#             crow_id = previous_action['crow_id']
#             crow_current_pos = crows[crow_id]
#             crow_current_x = crow_current_pos[0]
#             crow_current_y = crow_current_pos[1]
#             for row_idx, row in enumerate(scan_result):
#                 for col_idx, val in enumerate(row):
#                     relative_x = crow_current_x - 2 + row_idx
#                     relative_y = crow_current_y - 2 + col_idx
#                     if val == "W":
#                         if castle[relative_x][relative_y] != "W":
#                             uncovered_walls += 1
#                             walls_pos.add(f"{relative_x}-{relative_y}")
#                     castle[relative_x][relative_y] = val
#             # Save updated state
#             state.update({
#                 "castle": castle,
#                 "crows": crows,
#                 "uncovered_walls": uncovered_walls,
#                 "walls_pos": walls_pos,
#             })
#             cache.set(key, state, timeout=30)
#             return {
#                 "challenger_id": challenger_id,
#                 "game_id": game_id,
#                 "crow_id": crow_id,
#                 "action_type": "scan",
#             }

#         elif your_action == 'submit':
#             return {
#                 "challenger_id": challenger_id,
#                 "game_id": game_id,
#                 "action_type": "submit",
#                 "submission": list(walls_pos)
#             }


# from flask import Flask, request, jsonify
# import collections

# app = Flask(__name__)

# game_states = {}

# def initialize_game(test_case):
#     game_id = test_case['game_id']
#     crows_list = test_case['crows']
#     num_of_walls = test_case['num_of_walls']
#     L = test_case['length_of_grid']
#     grid = [['?' for _ in range(L)] for _ in range(L)]
#     crows = {}
#     for crow in crows_list:
#         cid = crow['id']
#         x = crow['x']
#         y = crow['y']
#         crows[cid] = (x, y)
#         grid[y][x] = '_'
#     return {
#         'grid': grid,
#         'crows': crows,
#         'num_walls': num_of_walls,
#         'L': L
#     }

# def has_unknown_in_5x5(grid, x, y, L):
#     for i in range(max(0, y-2), min(L, y+3)):
#         for j in range(max(0, x-2), min(L, x+3)):
#             if grid[i][j] == '?':
#                 return True
#     return False

# def find_nearest_empty_cell_with_unknowns(grid, start, L):
#     start_x, start_y = start
#     visited = set()
#     queue = collections.deque()
#     queue.append((start_x, start_y, 0))
#     visited.add((start_x, start_y))
#     while queue:
#         x, y, dist = queue.popleft()
#         if has_unknown_in_5x5(grid, x, y, L):
#             return (x, y)
#         for dx, dy in [(0,1), (0,-1), (1,0), (-1,0)]:
#             nx, ny = x + dx, y + dy
#             if 0 <= nx < L and 0 <= ny < L and grid[ny][nx] == '_' and (nx, ny) not in visited:
#                 visited.add((nx, ny))
#                 queue.append((nx, ny, dist+1))
#     return None

# def get_next_move(grid, start, target, L):
#     parent = {}
#     queue = collections.deque()
#     queue.append(start)
#     parent[start] = None
#     found = False
#     while queue:
#         x, y = queue.popleft()
#         if (x, y) == target:
#             found = True
#             break
#         for dx, dy in [(0,1), (0,-1), (1,0), (-1,0)]:
#             nx, ny = x + dx, y + dy
#             if 0 <= nx < L and 0 <= ny < L and grid[ny][nx] == '_' and (nx, ny) not in parent:
#                 parent[(nx, ny)] = (x, y)
#                 queue.append((nx, ny))
#     if not found:
#         return None
#     current = target
#     path = []
#     while current != start:
#         path.append(current)
#         current = parent[current]
#     path.reverse()
#     first_step = path[0]
#     sx, sy = start
#     fx, fy = first_step
#     if fx == sx + 1:
#         return 'E'
#     elif fx == sx - 1:
#         return 'W'
#     elif fy == sy + 1:
#         return 'S'
#     elif fy == sy - 1:
#         return 'N'
#     return None

# @app.route('/fog-of-wall', methods=['POST'])
# def fog_of_wall():
#     data = request.get_json()
#     challenger_id = data['challenger_id']
#     game_id = data['game_id']
#     key = (challenger_id, game_id)

#     if 'test_case' in data:
#         test_case = data['test_case']
#         state = initialize_game(test_case)
#         game_states[key] = state
#     else:
#         state = game_states.get(key)
#         if state is None:
#             return jsonify({'error': 'Game state not found'}), 400
#         previous_action = data['previous_action']
#         action_type = previous_action['your_action']
#         crow_id = previous_action['crow_id']
#         grid = state['grid']
#         crows = state['crows']
#         L = state['L']
#         if action_type == 'move':
#             direction = previous_action['direction']
#             move_result = previous_action['move_result']
#             new_x, new_y = move_result
#             old_x, old_y = crows[crow_id]
#             if new_x == old_x and new_y == old_y:
#                 if direction == 'N':
#                     wx, wy = old_x, old_y - 1
#                 elif direction == 'S':
#                     wx, wy = old_x, old_y + 1
#                 elif direction == 'E':
#                     wx, wy = old_x + 1, old_y
#                 elif direction == 'W':
#                     wx, wy = old_x - 1, old_y
#                 if 0 <= wx < L and 0 <= wy < L:
#                     grid[wy][wx] = 'W'
#             else:
#                 if grid[new_y][new_x] == '?':
#                     grid[new_y][new_x] = '_'
#                 crows[crow_id] = (new_x, new_y)
#         elif action_type == 'scan':
#             scan_result = previous_action['scan_result']
#             crow_x, crow_y = crows[crow_id]
#             for i in range(5):
#                 for j in range(5):
#                     abs_x = crow_x + (j - 2)
#                     abs_y = crow_y + (i - 2)
#                     if 0 <= abs_x < L and 0 <= abs_y < L:
#                         val = scan_result[i][j]
#                         if val == 'W' or val == '_' or val == 'C':
#                             grid[abs_y][abs_x] = val if val != 'C' else '_'

#     state = game_states[key]
#     grid = state['grid']
#     crows = state['crows']
#     num_walls = state['num_walls']
#     L = state['L']

#     discovered_walls = 0
#     for i in range(L):
#         for j in range(L):
#             if grid[i][j] == 'W':
#                 discovered_walls += 1

#     if discovered_walls == num_walls:
#         walls_list = []
#         for y in range(L):
#             for x in range(L):
#                 if grid[y][x] == 'W':
#                     walls_list.append(f"{x}-{y}")
#         return jsonify({
#             'challenger_id': challenger_id,
#             'game_id': game_id,
#             'action_type': 'submit',
#             'submission': walls_list
#         })

#     for crow_id, pos in crows.items():
#         x, y = pos
#         if has_unknown_in_5x5(grid, x, y, L):
#             return jsonify({
#                 'challenger_id': challenger_id,
#                 'game_id': game_id,
#                 'crow_id': crow_id,
#                 'action_type': 'scan'
#             })

#     crow_id = next(iter(crows))
#     pos = crows[crow_id]
#     target = find_nearest_empty_cell_with_unknowns(grid, pos, L)
#     if target is None:
#         walls_list = []
#         for y in range(L):
#             for x in range(L):
#                 if grid[y][x] == 'W':
#                     walls_list.append(f"{x}-{y}")
#         return jsonify({
#             'challenger_id': challenger_id,
#             'game_id': game_id,
#             'action_type': 'submit',
#             'submission': walls_list
#         })

#     direction = get_next_move(grid, pos, target, L)
#     if direction is None:
#         walls_list = []
#         for y in range(L):
#             for x in range(L):
#                 if grid[y][x] == 'W':
#                     walls_list.append(f"{x}-{y}")
#         return jsonify({
#             'challenger_id': challenger_id,
#             'game_id': game_id,
#             'action_type': 'submit',
#             'submission': walls_list
#         })

#     return jsonify({
#         'challenger_id': challenger_id,
#         'game_id': game_id,
#         'crow_id': crow_id,
#         'action_type': 'move',
#         'direction': direction
#     })

# if __name__ == '__main__':
#     app.run(host='0.0.0.0', port=5000)