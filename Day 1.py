from collections import Counter
import heapq

def top_three_frequent(nums: list[int]) -> list[int]:
    counts = Counter(nums)
    return [num for num, _ in counts.most_common(3)]

def bottom_three_frequent(nums: list[int]) -> list[int]:
    counts = Counter(nums)
    least_common = heapq.nsmallest(3, counts.items(), key=lambda x: x[1])
    return [num for num, _ in least_common]

def LoadListFromFile(filename: str) -> list[int]:
    with open(filename, 'r') as file:
        return [int(line.strip()) for line in file.readlines()]


myList = top_three_frequent(LoadListFromFile('Day 1.txt'))

myList2 = bottom_three_frequent(LoadListFromFile('Day 1.txt'))

print(myList[0] * myList[1] * myList[2])
print(myList2[0] * myList2[1] * myList2[2])