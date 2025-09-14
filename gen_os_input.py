import random
import json
from unittest import result

# Transformation functions
def mirror_words(x):
	return ' '.join([w[::-1] for w in x.split()])

def encode_mirror_alphabet(x):
	def mirror_char(c):
		if c.islower():
			return chr(ord('a') + (25 - (ord(c) - ord('a'))))
		elif c.isupper():
			return chr(ord('A') + (25 - (ord(c) - ord('A'))))
		else:
			return c
	return ''.join(mirror_char(c) for c in x)

def toggle_case(x):
	return x.swapcase()

def swap_pairs(x):
	def swap(word):
		chars = list(word)
		for i in range(0, len(chars) - 1, 2):
			chars[i], chars[i+1] = chars[i+1], chars[i]
		return ''.join(chars)
	return ' '.join([swap(w) for w in x.split()])

def encode_index_parity(x):
	def parity(word):
		even = word[::2]
		odd = word[1::2]
		return even + odd
	return ' '.join([parity(w) for w in x.split()])

def double_consonants(x):
	vowels = set('aeiouAEIOU')
	result = []
	for c in x:
		if c.isalpha() and c not in vowels:
			result.append(c)
			result.append(c)
		else:
			result.append(c)
	return ''.join(result)

transform_map = {
	'mirror_words': mirror_words,
	'encode_mirror_alphabet': encode_mirror_alphabet,
	'toggle_case': toggle_case,
	'swap_pairs': swap_pairs,
	'encode_index_parity': encode_index_parity,
	'double_consonants': double_consonants,
}


def apply_transformations(word, sequence, depth=0):
    if isinstance(sequence, list):
        # Check if it's a nested structure [fn, inner] or flat list
        if len(sequence) == 2 and isinstance(sequence[1], (list, str)) and isinstance(sequence[0], str):
            # Nested: A(B(x)) - apply B(x) first, then A
            inner_result = apply_transformations(word, sequence[1], depth+1)
            result = transform_map[sequence[0]](inner_result)
            if depth == 0:
                print(f"After {sequence[0]} (nested):", result)
            return result
        else:
            # Flat sequence: apply each item in order (can be mix of nested and single)
            result = word
            for item in sequence:
                if isinstance(item, list):
                    # This item is nested
                    result = apply_transformations(result, item, depth)
                else:
                    # This item is a single function
                    result = transform_map[item](result)
                    if depth == 0:
                        print(f"After {item}:", result)
            return result
    else:
        # Single function
        result = transform_map[sequence](word)
        if depth == 0:
            print(f"After {sequence}:", result)
        return result

def random_transform_sequence(n=5, allow_repeat=True, max_depth=2, allow_nest=True):
    # When allow_nest=True, it can generate both nested and single transformations
    # When allow_nest=False, it only generates flat sequences
    
    if allow_nest and max_depth > 1 and random.random() < 0.4:
        # Sometimes create nested: A(B(x))
        fn = random.choice(list(transform_map.keys()))
        inner_seq = random_transform_sequence(n=random.randint(1, max(1, n//2)), allow_repeat=allow_repeat, max_depth=max_depth-1, allow_nest=allow_nest)
        return [fn, inner_seq]
    else:
        # Create flat sequence or single transformation
        if n == 1:
            # Single transformation
            return random.choice(list(transform_map.keys()))
        else:
            # Flat sequence: can mix nested and single
            seq = []
            remaining = n
            while remaining > 0:
                if allow_nest and remaining > 1 and random.random() < 0.3:
                    # Add a nested transformation
                    fn = random.choice(list(transform_map.keys()))
                    inner_seq = random_transform_sequence(n=random.randint(1, 2), allow_repeat=allow_repeat, max_depth=max_depth-1, allow_nest=True)
                    seq.append([fn, inner_seq])
                    remaining -= 2  # nested counts as 2
                else:
                    # Add a single function
                    fn = random.choice(list(transform_map.keys())) if allow_repeat else random.sample(list(transform_map.keys()), 1)[0]
                    seq.append(fn)
                    remaining -= 1
            return seq

def sequence_to_str(sequence):
    # Formats nested sequence properly
    if isinstance(sequence, list):
        if len(sequence) == 2 and isinstance(sequence[1], (list, str)) and isinstance(sequence[0], str):
            # Nested: A(B(x))
            return f"{sequence[0]}({sequence_to_str(sequence[1])})"
        else:
            # Flat or mixed: convert to string representation
            parts = []
            for item in sequence:
                if isinstance(item, list):
                    parts.append(sequence_to_str(item))
                else:
                    parts.append(f"{item}(x)")
            return ", ".join(parts)
    else:
        return f"{sequence}(x)"
def main():
    original_word = "MARco BANK"
    allow_nest = True  # Change to False to disable nesting
    sequence = random_transform_sequence(n=random.randint(3,5), allow_repeat=True, max_depth=3, allow_nest=allow_nest)
    transformed = apply_transformations(original_word, sequence)
    # Format for challenge_one
    transformations_str = "[" + sequence_to_str(sequence) + "]"
    challenge_one = {
        "transformations": transformations_str,
        "transformed_encrypted_word": transformed
    }
    print("Input for challenge_one:")
    print(json.dumps({"challenge_one": challenge_one}, indent=2))
    print("Original word:", original_word)
    
if __name__ == "__main__":
	main()
