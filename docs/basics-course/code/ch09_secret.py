secret = 7
guess = 0
while guess != secret:
    guess = int(input("Guess: "))
    if guess < secret:
        print("Higher!")
    elif guess > secret:
        print("Lower!")
print("Correct! Free samosa.")
