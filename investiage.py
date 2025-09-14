# Python program to find all the 
# cycles in an undirected graph

# Function to check if a node is 
# visited in the current path
def visited(node, path):
    return node in path

# Function to rotate a cycle such that 
# it starts with the smallest node
def rotate_to_smallest(path):
    min_index = path.index(min(path))
    return path[min_index:] + path[:min_index]

# Function to invert the cycle order
def invert(path):
    return rotate_to_smallest(path[::-1])

# Function to check if a cycle is new
def is_new(path, cycles):
    return path not in cycles

# Function to find new cycles in the graph
def find_new_cycles(path, graph, cycles, paths, indexes):
    # print("Current path:", path)
    start_node = path[0]
    
    # Visit each edge and node of each edge
    for i, (node1, node2) in enumerate(graph):
        if len(cycles) > 0:
            break
        # print("Exploring edge", i, ":", (node1, node2))
        if start_node in (node1, node2):
            next_node = node2 if node1 == start_node else node1
            new_indexes = indexes + [i]
            
            if not visited(next_node, path):
                # Neighbor node not on path yet
                sub = [next_node] + path
 
                # Explore extended path
                find_new_cycles(sub, graph, cycles, paths, new_indexes)
            elif len(path) > 2 and next_node == path[-1]:
                # Cycle found
                # print("Path found:", path)
                # print("current indexes:", new_indexes)
                p = rotate_to_smallest(path)
                inv = invert(p)

                if is_new(p, cycles) and is_new(inv, cycles):
                    cycles.append(p)
                    paths.append(new_indexes)

# Main function to initiate cycle detection
def investigate(data):
    # networks = data['networks']
    output = []
    for network in data:
        cycles = []
        paths = []
    
        networkId = network['networkId']
        network_list = network['network']
        graph = []
        
        for edge in network_list:
            graph.append([edge["spy1"], edge["spy2"]])

        for i, edge in enumerate(network_list):
            find_new_cycles([edge["spy1"]], graph, cycles, paths, [])
            find_new_cycles([edge["spy2"]], graph, cycles, paths, [])

        # print("Solution: ", cycles)
        # print("Paths: ", paths)
        
        solution = sorted(paths[0])
        
        extraChannels = []
        for i in solution:
            extraChannels.append({
                "spy1": graph[i][0],
                "spy2": graph[i][1]
            })
        
        result = {
            "networkId": networkId,
            "extraChannels": extraChannels
        }

        output.append(result)
        
    return {
        "networks": output
    }