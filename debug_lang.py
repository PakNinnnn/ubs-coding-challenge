from duolingo import detect_language

test_strings = ["one hundred twenty", "one thousand one hundred"]
for s in test_strings:
    lang = detect_language(s)
    print(f"'{s}' detected as: {lang}")
    
    # Check if any English words are found
    english_words = ['one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety', 'hundred', 'thousand', 'million']
    found_words = [word for word in english_words if word in s.lower()]
    print(f"  Found English words: {found_words}")
    
    # Check if 'und' is found
    print(f"  Contains 'und': {'und' in s.lower()}")
    print(f"  Ends with 'zig': {s.lower().endswith('zig')}")
    print()
