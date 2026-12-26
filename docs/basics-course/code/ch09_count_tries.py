secret = 7
guess = 0
tries = 0
while guess != secret:
    guess = int(input("Guess: "))
    tries = tries + 1
print("Tries:", tries)
