menu = {"tea": 15, "pao": 40}
order = ["tea", "tea", "pao"]
total = 0
for item in order:
    total = total + menu[item]
print("Total Rs", total)
