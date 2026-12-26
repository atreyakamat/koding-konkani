food = {"asha": "dosa"}
food["joe"] = "pao"
name = input("Who? ").lower()
if name in food:
    print("Loves", food[name])
else:
    print("I don't know them.")
