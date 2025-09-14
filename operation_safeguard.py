import json
import re

# Helper functions for transformations
def is_vowel(c):
    return c.lower() in 'aeiou'

def inverse_double_consonants(s):
    result = ''
    i = 0
    while i < len(s):
        char = s[i]
        j = i
        while j < len(s) and s[j] == char:
            j += 1
        count = j - i
        if not char.isalpha() or is_vowel(char):
            result += char * count
        else:
            if count % 2 != 0:
                raise ValueError(f"Invalid consonant run length for {char}")
            result += char * (count // 2)
        i = j
    return result

def inverse_encode_index_parity(s):
    words = s.split()
    new_words = []
    for word in words:
        n = len(word)
        num_even = (n + 1) // 2
        even_part = word[:num_even]
        odd_part = word[num_even:]
        orig_list = [None] * n
        for k in range(n):
            if k % 2 == 0:
                orig_list[k] = even_part[k // 2]
            else:
                orig_list[k] = odd_part[(k - 1) // 2]
        new_words.append(''.join(orig_list))
    return ' '.join(new_words)

def swap_pairs(s):
    words = s.split()
    new_words = []
    for word in words:
        new_word = ''
        for k in range(0, len(word), 2):
            if k + 1 < len(word):
                new_word += word[k + 1] + word[k]
            else:
                new_word += word[k]
        new_words.append(new_word)
    return ' '.join(new_words)

def mirror_words(s):
    words = s.split()
    new_words = [w[::-1] for w in words]
    return ' '.join(new_words)

def toggle_case(s):
    return ''.join(c.lower() if c.isupper() else c.upper() if c.isalpha() else c for c in s)

def encode_mirror_alphabet(s):
    def mirror(c):
        if c.islower():
            return chr(ord('a') + ord('z') - ord(c))
        elif c.isupper():
            return chr(ord('A') + ord('Z') - ord(c))
        else:
            return c
    return ''.join(mirror(c) for c in s)

# Map transformations to their inverse functions
inverse_map = {
    "mirror_words": mirror_words,  # Self-inverse
    "encode_mirror_alphabet": encode_mirror_alphabet,  # Self-inverse
    "toggle_case": toggle_case,  # Self-inverse
    "swap_pairs": swap_pairs,  # Self-inverse
    "encode_index_parity": inverse_encode_index_parity,
    "double_consonants": inverse_double_consonants
}

# Parser for nested transformations
def parse_transformation(s):
    s = s.replace('(x)', '')  # Remove placeholders
    def parse(i):
        func = ''
        while i < len(s) and (s[i].isalnum() or s[i] == '_'):
            func += s[i]
            i += 1
        func = func.strip()
        if not func:
            raise ValueError("No function name found")
        if i < len(s) and s[i] == '(':
            i += 1  # Consume '('
            inner, i = parse(i)
            if i >= len(s) or s[i] != ')':
                raise ValueError("Mismatched parentheses")
            i += 1  # Consume ')'
            return [func, inner], i
        else:
            return func, i
    parsed, end = parse(0)
    if end != len(s):
        raise ValueError("Extra characters after parsing")
    return parsed

# Apply inverse transformations recursively
def apply_inverse(tree, word):
    if isinstance(tree, str):
        if tree not in inverse_map:
            raise ValueError(f"Unknown transformation: {tree}")
        return inverse_map[tree](word)
    else:
        func, inner = tree
        word = inverse_map[func](word)
        return apply_inverse(inner, word)

def solve_challenge_one(data):
    transformations = data["challenge_one"]["transformations"]
    transformed = data["challenge_one"]["transformed_encrypted_word"]
    result = transformed
    for trans_str in reversed(transformations):
        parsed = parse_transformation(trans_str)
        result = apply_inverse(parsed, result)
    return result



def rail_fence_decrypt(ciphertext, rails=3):
    n = len(ciphertext)
    # Initialize the rail matrix
    fence = [['\n' for _ in range(n)] for _ in range(rails)]
    dir_down = None
    row, col = 0, 0
    
    # Mark the rails
    for i in range(n):
        if row == 0:
            dir_down = True
        if row == rails - 1:
            dir_down = False
        fence[row][col] = '*'
        col += 1
        row += 1 if dir_down else -1
    
    # Fill the rail matrix with the ciphertext
    index = 0
    for i in range(rails):
        for j in range(n):
            if fence[i][j] == '*' and index < n:
                fence[i][j] = ciphertext[index]
                index += 1
    
    # Read the matrix to get plaintext
    result = []
    row, col = 0, 0
    for i in range(n):
        if row == 0:
            dir_down = True
        if row == rails - 1:
            dir_down = False
        if fence[row][col] != '*':
            result.append(fence[row][col])
        col += 1
        row += 1 if dir_down else -1
    
    return ''.join(result)

def keyword_substitution_decrypt(ciphertext, keyword="SHADOW"):
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    keyword = "".join(dict.fromkeys(keyword.upper()))
    key_alphabet = keyword + "".join(c for c in alphabet if c not in keyword)
    table = str.maketrans(key_alphabet, alphabet)
    return ciphertext.upper().translate(table)

def polybius_decrypt(ciphertext):
    square = {
        '11': 'A', '12': 'B', '13': 'C', '14': 'D', '15': 'E',
        '21': 'F', '22': 'G', '23': 'H', '24': 'I', '25': 'J',
        '31': 'K', '32': 'L', '33': 'M', '34': 'N', '35': 'O',
        '41': 'P', '42': 'Q', '43': 'R', '44': 'S', '45': 'T',
        '51': 'U', '52': 'V', '53': 'W', '54': 'X', '55': 'Y'
    }
    # Convert pairs of digits to letters
    result = ''
    for i in range(0, len(ciphertext), 2):
        pair = ciphertext[i:i+2]
        result += square.get(pair, '')
    return result

def rotation_cipher_decrypt(ciphertext, shift=13):
    result = []
    for char in ciphertext:
        if char.isalpha():
            base = ord('A') if char.isupper() else ord('a')
            result.append(chr((ord(char) - base - shift) % 26 + base))
        else:
            result.append(char)
    return ''.join(result)

def parse_and_decrypt_log(log_entry):
    # Parse the log entry
    print(log_entry)
    fields = dict(re.findall(r'(\w+): ([^\|]+)', log_entry))
    cipher_type = fields.get('CIPHER_TYPE', '').upper().strip()
    encrypted_payload = fields.get('ENCRYPTED_PAYLOAD', '').strip()  # <-- strip here
    print(f"Cipher type: {cipher_type}, Encrypted payload: {encrypted_payload}")
    
    
    decrypted = ''
    # Decrypt based on cipher type
    if cipher_type == 'RAILFENCE':
        decrypted = rail_fence_decrypt(encrypted_payload)
    elif cipher_type == 'KEYWORD':
        decrypted = keyword_substitution_decrypt(encrypted_payload)
    elif cipher_type == 'POLYBIUS':
        decrypted = polybius_decrypt(encrypted_payload)
    elif cipher_type == 'ROTATION_CIPHER':
        print("Using rotation cipher decryption")
        decrypted = rotation_cipher_decrypt(encrypted_payload)
    else:
        decrypted = encrypted_payload  # Default to original if unknown cipher
    
    return decrypted


def solve(payload):
    result = {
        "challenge_one": solve_challenge_one(payload),
        "challenge_two": "value_from_challenge_2",
        "challenge_three": parse_and_decrypt_log(payload["challenge_three"]),
        "challenge_four": "final_decrypted_value"
    }
    
    return result

if __name__ == "__main__":
    # Example usage (assuming input data is provided as a dict)
    input_data = {
        "challenge_one": {
            "transformations": [
            "mirror_words(x)",
            "encode_mirror_alphabet(double_consonants(x))",
            "toggle_case(x)",
            "swap_pairs(encode_index_parity(mirror_words(x)))",
            "double_consonants(x)"
            ],
            "transformed_encrypted_word": "zznnxxIInnLLxx ZZyyPPmmmmyyPP"
        },
        "challenge_two": [
            ["<LAT>", "<LONG>"],
            ["<LAT>", "<LONG>"],
            ["<LAT>", "<LONG>"],
            ["<LAT>", "<LONG>"]
        ],
        "challenge_three": "PRIORITY: HIGH | SOURCE: C2_ALPHA | CIPHER_TYPE: ROTATION_CIPHER | SESSION_ID: SES_445 | CLASSIFICATION: OPERATION_KEY | ENCRYPTED_PAYLOAD: SVERJNYY | ENTRY_ID: LOG_3646 | TIMESTAMP: 2025-01-11 00:42:34 UTC"
    }

    # Compute only challenge_one
    result = {
        "challenge_one": solve_challenge_one(input_data),
        "challenge_two": "value_from_challenge_2",
        "challenge_three": parse_and_decrypt_log(input_data["challenge_three"]),
        "challenge_four": "final_decrypted_value"
    }
    

    # Output as JSON
    print(json.dumps(result, indent=2))