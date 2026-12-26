menu = {"tea": 15, "samosa": 20}
item = input("What do you want? ")
if item in menu:
    print("Rs", menu[item])
else:
    print("We don't have that.")
