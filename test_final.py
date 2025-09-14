import json
from duolingo import duolingo

# Test Part 2 with the exact example
test_part_2 = {
    "part": "TWO",
    "challenge": 2000,
    "challengeInput": {
        "unsortedList": ["MCMXCIX", "one hundred twenty", "四十五", "XLIX", "五萬四千三百二十一", "siebenundachtzig", "dreihundertelf", "one thousand one hundred", "100000"]
    }
}

result = duolingo(test_part_2)
expected = ["四十五", "XLIX", "siebenundachtzig", "one hundred twenty", "dreihundertelf", "one thousand one hundred", "MCMXCIX", "五萬四千三百二十一", "100000"]

print("Actual result:")
print(json.dumps(result, ensure_ascii=False, indent=2))

print("\nExpected result:")
print(json.dumps({"sortedList": expected}, ensure_ascii=False, indent=2))

print("\nMatches expected:", result["sortedList"] == expected)
