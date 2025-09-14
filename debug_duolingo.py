import json
from duolingo import *

# Test the conversion of each number in the Part 2 example
test_numbers = ["MCMXCIX", "one hundred twenty", "四十五", "XLIX", "五萬四千三百二十一", "siebenundachtzig", "dreihundertelf", "one thousand one hundred", "100000"]

print("Debug analysis:")
for num in test_numbers:
    int_val = convert_to_int(num)
    lang = detect_language(num)
    priority = get_language_priority(num)
    if lang == 'chinese':
        is_trad = is_traditional_chinese(num)
        if is_trad:
            priority = 2
        else:
            priority = 3
    print(f"{num} -> {int_val} (lang: {lang}, priority: {priority})")

print("\nExpected order:")
expected = ["四十五", "XLIX", "siebenundachtzig", "one hundred twenty", "dreihundertelf", "one thousand one hundred", "MCMXCIX", "五萬四千三百二十一", "100000"]
for i, num in enumerate(expected):
    int_val = convert_to_int(num)
    print(f"{i+1}. {num} -> {int_val}")
