bills = [60, 95, 40, 120, 75]
biggest = bills[0]
for b in bills:
    if b > biggest:
        biggest = b
print("Biggest: Rs", biggest)
