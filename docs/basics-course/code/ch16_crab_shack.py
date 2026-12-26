menu = {
    "tea": 15,
    "samosa": 20,
    "pao": 40,
    "soda": 30,
}

def show_menu():
    print("--- CRAB SHACK ---")
    for item in menu:
        print(item, menu[item])

def take_order():
    order = []
    item = input("Item? ").lower()
    while item != "done":
        if item in menu:
            order.append(item)
        else:
            print("Not on menu.")
        item = input("> ").lower()
    return order

def add_bill(order):
    total = 0
    for item in order:
        total = total + menu[item]
    return total

def print_bill(name, order, total):
    print("--- BILL:", name, "---")
    for item in order:
        print(item, menu[item])
    if total >= 100:
        total = total - 10
        print("Discount Rs 10")
    print("PLEASE PAY Rs", total)

show_menu()
name = input("Your name? ")
order = take_order()
total = add_bill(order)
print_bill(name, order, total)
print("Thank you! Come again.")
