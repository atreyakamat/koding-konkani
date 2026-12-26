s = int(input("Sugar, 0 to 5? "))
while s < 0 or s > 5:
    print("Your dentist called.")
    s = int(input("Again? "))
print(f"{s} spoons. Coming up!")
