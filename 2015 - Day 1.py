def FindFloor(instructions: str) -> int:
    floor = 0
    for char in instructions:
        if char == '(':
            floor += 1
        elif char == ')':
            floor -= 1
    return floor

def FindBasement(instructions: str) -> int:
    floor = 0
    for i in range(len(instructions)):
        if instructions[i] == '(':
            floor += 1
        elif instructions[i] == ')':
            floor -= 1
        if floor == -1:
            return i + 1
    return floor

with open("2015 - Day 1.txt", "r") as file:
    myInstructions = file.read().strip()

print(FindFloor(myInstructions))
print(FindBasement(myInstructions))