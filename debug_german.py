from duolingo import german_word_to_int

word = "dreihundertelf"
print(f"Converting '{word}':")

# Manual debugging
parts = word.split('hundert')
print(f"Parts after splitting on 'hundert': {parts}")

german_numbers = {
    'null': 0, 'eins': 1, 'ein': 1, 'eine': 1, 'zwei': 2, 'drei': 3, 'vier': 4, 'fünf': 5,
    'sechs': 6, 'sieben': 7, 'acht': 8, 'neun': 9, 'zehn': 10,
    'elf': 11, 'zwölf': 12, 'dreizehn': 13, 'vierzehn': 14, 'fünfzehn': 15,
    'sechzehn': 16, 'siebzehn': 17, 'achtzehn': 18, 'neunzehn': 19,
    'zwanzig': 20, 'dreißig': 30, 'vierzig': 40, 'fünfzig': 50,
    'sechzig': 60, 'siebzig': 70, 'achtzig': 80, 'neunzig': 90,
    'hundert': 100, 'tausend': 1000, 'million': 1000000
}

if parts[0] in german_numbers:
    print(f"'{parts[0]}' = {german_numbers[parts[0]]}")
else:
    print(f"'{parts[0]}' not found in german_numbers")

if len(parts) > 1 and parts[1]:
    remainder = parts[1]
    print(f"Remainder: '{remainder}'")
    if remainder in german_numbers:
        print(f"'{remainder}' = {german_numbers[remainder]}")
    else:
        print(f"'{remainder}' not found in german_numbers")

result = german_word_to_int(word)
print(f"Final result: {result}")
