import random

top_of_range = input("Type a number: ")

if top_of_range.isdigit():
    top_of_range = int(top_of_range)

    if top_of_range <= 0:
        print('Please type a number larger than 0 next time. ')
        quit()
else:
    print('Please type a number next time. ')
    quit()

random_number = random.randint(0, top_of_range)
guesses = 0

while True:
    guesses += 1
    user_guess = input('Make a guess: ')
    if user_guess.isdigit():
        user_guess = int(user_guess)

    else:
        print('Please type a number')
        continue

    if user_guess == random_number:
        print("You got it! ")
        break
    elif user_guess > random_number:
        print("You were above the number!")
    else:
        print("You were below the number!")

print("You got it in", guesses, "guesses")

# Invariant (checked by test_numberguess_invariants.py):
#   - For any digit string top_of_range representing an integer N >= 1 (lines 5-13),
#     random_number satisfies 0 <= random_number <= N (line 15).
#   - Each iteration of the guessing loop (lines 18-34) reads one guess and
#     increments guesses by 1 (lines 19-20), emitting 'You were above the number!'
#     iff guess > random_number, 'You were below the number!' iff guess < random_number,
#     or 'You got it! ' on equality, ending with 'You got it in <guesses> guesses'
#     where total input() calls == 1 + guesses (lines 3, 19-20, 36).

