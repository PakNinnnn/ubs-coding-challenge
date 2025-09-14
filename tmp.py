import numpy as np
import random
import json

def generate_json_input(num_series=100, length=1000, null_fraction=0.1, noise_scale=0.05):
    """
    Generate a JSON input with multiple lists inside "series", each with some values as `null`.
    Also returns the ground-truth signals before nulls are inserted.
    """
    series_list = []
    ground_truth_list = []

    for _ in range(num_series):
        x = np.linspace(0, 10, length)
        trend = 0.05 * x**2 - 0.3 * x + 1.5
        periodic = 0.5 * np.sin(2 * np.pi * x / 20)
        noise = np.random.normal(scale=noise_scale, size=length)
        signal = trend + periodic + noise

        ground_truth = [round(val, 4) for val in signal]

        num_nulls = int(null_fraction * length)
        null_indices = random.sample(range(length), num_nulls)
        signal_with_nulls = [round(val, 4) for val in signal]
        for idx in null_indices:
            signal_with_nulls[idx] = None

        series_list.append(signal_with_nulls)
        ground_truth_list.append(ground_truth)

    json_input = {
        "series": series_list
    }

    return json_input, ground_truth_list

# Generate the JSON input and ground-truth
json_input, ground_truth_list = generate_json_input(num_series=100)

# Write input to input.json
with open("input.json", "w") as f:
    json.dump(json_input, f, indent=2)

# Write ground-truth to answer.json
with open("answer.json", "w") as f:
    json.dump({"answer": ground_truth_list}, f, indent=2)