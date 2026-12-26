for n in range(1, 16):
    if n % 3 == 0 and n % 5 == 0:
        print("Tea Pao")
    elif n % 3 == 0:
        print("Tea")
    elif n % 5 == 0:
        print("Pao")
    else:
        print(n)
