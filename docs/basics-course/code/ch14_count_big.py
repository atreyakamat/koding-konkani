bills = [60, 95, 40, 120, 75]
count = 0
for b in bills:
    if b >= 50:
        count = count + 1
print("Big bills:", count)
