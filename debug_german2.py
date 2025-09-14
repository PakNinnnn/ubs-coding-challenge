def german_word_to_int_debug(word: str) -> int:
    """Convert German number word to integer."""
    word = word.lower().strip()
    
    german_numbers = {
        'null': 0, 'eins': 1, 'ein': 1, 'eine': 1, 'zwei': 2, 'drei': 3, 'vier': 4, 'fünf': 5,
        'sechs': 6, 'sieben': 7, 'acht': 8, 'neun': 9, 'zehn': 10,
        'elf': 11, 'zwölf': 12, 'dreizehn': 13, 'vierzehn': 14, 'fünfzehn': 15,
        'sechzehn': 16, 'siebzehn': 17, 'achtzehn': 18, 'neunzehn': 19,
        'zwanzig': 20, 'dreißig': 30, 'vierzig': 40, 'fünfzig': 50,
        'sechzig': 60, 'siebzig': 70, 'achtzig': 80, 'neunzig': 90,
        'hundert': 100, 'tausend': 1000, 'million': 1000000
    }
    
    print(f"Processing word: '{word}'")
    
    if word in german_numbers:
        print(f"Found direct match: {german_numbers[word]}")
        return german_numbers[word]
    
    # Handle compound numbers like "siebenundachtzig" (87)
    if 'und' in word:
        print(f"Contains 'und'")
        parts = word.split('und')
        if len(parts) == 2:
            ones = parts[0]
            tens = parts[1]
            result = german_numbers.get(ones, 0) + german_numbers.get(tens, 0)
            print(f"'{ones}' + '{tens}' = {german_numbers.get(ones, 0)} + {german_numbers.get(tens, 0)} = {result}")
            return result
    
    # Handle numbers like "dreihundertelf" (311)
    total = 0
    print(f"Checking for 'hundert' in '{word}': {'hundert' in word}")
    if 'hundert' in word:
        parts = word.split('hundert')
        print(f"Split on 'hundert': {parts}")
        if parts[0] in german_numbers:
            hundreds = german_numbers[parts[0]] * 100
            total += hundreds
            print(f"Adding hundreds: {parts[0]} * 100 = {hundreds}")
        if len(parts) > 1 and parts[1]:
            remainder = parts[1]
            print(f"Processing remainder: '{remainder}'")
            if remainder in german_numbers:
                remainder_val = german_numbers[remainder]
                total += remainder_val
                print(f"Adding remainder: {remainder_val}")
            elif 'und' in remainder:
                sub_parts = remainder.split('und')
                if len(sub_parts) == 2:
                    sub_result = german_numbers.get(sub_parts[0], 0) + german_numbers.get(sub_parts[1], 0)
                    total += sub_result
                    print(f"Adding sub-parts: {sub_result}")
        print(f"Total so far: {total}")
        return total
    
    result = german_numbers.get(word, 0)
    print(f"Default lookup result: {result}")
    return result

# Test
word = "dreihundertelf"
result = german_word_to_int_debug(word)
print(f"Final result: {result}")
