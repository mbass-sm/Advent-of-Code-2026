def minCost(n):
#    currentArray = []
#    currentArray.append(n)
#    tempArray = []
#    costCounter = 0
#    
#    while max(currentArray) > 1:
#        for i in range(len(currentArray)):
#            if currentArray[i] == 1:
#                next
#            else:
#                tempArray.append(currentArray[i] - 1)
#                costCounter += currentArray[i] - 1
#        currentArray = tempArray
#        tempArray = []
#
#    # Replace this placeholder return statement with your code
#    return costCounter
    return n * (n - 1) // 2 if n > 1 else 0

print(minCost(1)) # 0
print(minCost(2)) # 1
print(minCost(7)) # 21
print(minCost(1000000)) # 499999500000
print(minCost(50000000)) # 1249999975000000
print(minCost(1000000000)) # 499999999500000000
print(minCost(123467895019823746500987457))