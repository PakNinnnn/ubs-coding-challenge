import os
from flask import jsonify
import requests
import json


url = "https://openrouter.ai/api/v1/chat/completions"
API = ""
headers = {
    "Authorization": f"Bearer {API}",
    "Content-Type": "application/json"
}

def interact_llm(base64_image):
    data_url = f"data:image/jpeg;base64,{base64_image}"
    
    messages = [
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": '''Analyze the provided image of a weighted undirected graph. The image contains black circles (nodes) and edges with weights shown as numbers near the middle of each edge.

Extract the graph and return it in the following JSON format:
{
    "nodes": ["A", "B", "C", ...],
    "edges": [
        {"from": "A", "to": "B", "weight": 5},
        {"from": "B", "to": "C", "weight": 3},
        ...
    ]
}

Guidelines:
1. The image comes with nodes and their corresponding labels.
2. For each edge, identify the two nodes it connects and its weight.
3. Ensure all edges are included and weights are positive integers.
4. The graph is connected and undirected.

Return only the JSON object without any additional text. '''
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": data_url
                    }
                }
            ]
        }
    ]
    payload = {
        "model": "google/gemini-2.5-flash",
        "messages": messages
    }
    response = requests.post(url, headers=headers, json=payload)
    return response.json()['choices'][0]['message']['content']

def compute_mst_weight(graph_data):
    """
    Compute the Minimum Spanning Tree weight using Prim's algorithm.
    
    Args:
        graph_data: Dictionary with 'nodes' and 'edges' keys
        
    Returns:
        int: Total weight of the MST
    """
    nodes = graph_data['nodes']
    edges = graph_data['edges']
    
    # Create a mapping from node labels to indices
    node_to_index = {node: idx for idx, node in enumerate(nodes)}
    num_nodes = len(nodes)
    
    # Build the graph as an adjacency list
    graph = {i: {} for i in range(num_nodes)}
    for edge in edges:
        i = node_to_index[edge['from']]
        j = node_to_index[edge['to']]
        weight = edge['weight']
        graph[i][j] = weight
        graph[j][i] = weight
    
    # Prim's algorithm
    visited = set()
    start_node = 0
    visited.add(start_node)
    total_weight = 0
    
    while len(visited) < num_nodes:
        min_edge = None
        for node in visited:
            for neighbor, weight in graph[node].items():
                if neighbor not in visited:
                    if min_edge is None or weight < min_edge[2]:
                        min_edge = (node, neighbor, weight)
        if min_edge:
            visited.add(min_edge[1])
            total_weight += min_edge[2]
    
    return total_weight

def visualize_mst_edges(graph_data):
    """
    Helper function to show which edges are included in the MST.
    This helps verify the result.
    """
    nodes = graph_data['nodes']
    edges = graph_data['edges']
    
    node_to_index = {node: idx for idx, node in enumerate(nodes)}
    num_nodes = len(nodes)
    
    # Build the graph as an adjacency list
    graph = {i: {} for i in range(num_nodes)}
    for edge in edges:
        i = node_to_index[edge['from']]
        j = node_to_index[edge['to']]
        weight = edge['weight']
        graph[i][j] = weight
        graph[j][i] = weight
    
    # Prim's algorithm that also tracks the edges used
    visited = set()
    start_node = 0
    visited.add(start_node)
    mst_edges = []
    total_weight = 0
    
    while len(visited) < num_nodes:
        min_edge = None
        for node in visited:
            for neighbor, weight in graph[node].items():
                if neighbor not in visited:
                    if min_edge is None or weight < min_edge[2]:
                        min_edge = (node, neighbor, weight)
        if min_edge:
            visited.add(min_edge[1])
            mst_edges.append((min_edge[0], min_edge[1], min_edge[2]))
            total_weight += min_edge[2]
    
    # Convert back to node labels
    index_to_node = {idx: node for node, idx in node_to_index.items()}
    mst_edges_with_labels = []
    for edge in mst_edges:
        from_node = index_to_node[edge[0]]
        to_node = index_to_node[edge[1]]
        weight = edge[2]
        mst_edges_with_labels.append({"from": from_node, "to": to_node, "weight": weight})
    
    return mst_edges_with_labels, total_weight

def test_single(base64_img):
    llm_response = interact_llm(base64_img)
      
    if llm_response.startswith('```json'):
        llm_response = llm_response[7:]  # Remove ```json
    if llm_response.endswith('```'):
        llm_response = llm_response[:-3]  # Remove ```
    # Also handle case where it might start with just ```
    if llm_response.startswith('```'):
        llm_response = llm_response[3:]  # Remove ```
    if llm_response.endswith('```'):
        llm_response = llm_response[:-3]  # Remove ```
    
    # Strip any remaining whitespace
    llm_response = llm_response.strip()
    print("LLM Response:", llm_response)  # Debug print
    
    # Step 2: Parse JSON response
    try:
        graph_data = json.loads(llm_response)
    except json.JSONDecodeError:
        return {"error": "Failed to parse LLM response as JSON"}
    
    # Step 3: Compute MST
    mst_edges, total_weight = visualize_mst_edges(graph_data)
    
    print({
        "graph": graph_data,
        "mst_weight": total_weight,
        "mst_edges": mst_edges
    })
    
    # Step 4: Prepare output
    result = {
    "value": total_weight,
    }
    
def process_image_and_compute_mst(payload):
    """
    Pipeline function to:
    1. Interact with LLM to extract graph data from image
    2. Parse the JSON response
    3. Compute MST weight and edges
    4. Return results as JSON
    """
    # Step 1: Get graph data from LLM
    responses = []
    
    for item in payload:
      
      llm_response = interact_llm(item.get("image"))
      
      if llm_response.startswith('```json'):
          llm_response = llm_response[7:]  # Remove ```json
      if llm_response.endswith('```'):
          llm_response = llm_response[:-3]  # Remove ```
      # Also handle case where it might start with just ```
      if llm_response.startswith('```'):
          llm_response = llm_response[3:]  # Remove ```
      if llm_response.endswith('```'):
          llm_response = llm_response[:-3]  # Remove ```
      
      # Strip any remaining whitespace
      llm_response = llm_response.strip()
      print("LLM Response:", llm_response)  # Debug print
      
      # Step 2: Parse JSON response
      try:
          graph_data = json.loads(llm_response)
      except json.JSONDecodeError:
          return {"error": "Failed to parse LLM response as JSON"}
      
      # Step 3: Compute MST
      mst_edges, total_weight = visualize_mst_edges(graph_data)
      
      print({
          "graph": graph_data,
          "mst_weight": total_weight,
          "mst_edges": mst_edges
      })
      
      # Step 4: Prepare output
      result = {
        "value": total_weight,
      }
      responses.append(result)
    
    return responses

# Example usage
if __name__ == "__main__":
    base64_image = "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"    
    result_json = test_single(base64_image)
    print(result_json)
