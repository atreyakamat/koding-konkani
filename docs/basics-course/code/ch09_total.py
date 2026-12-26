total = 0
price = int(input("Price? "))
while price != 0:
    total = total + price
    price = int(input("Next? "))
print("Total Rs", total)
