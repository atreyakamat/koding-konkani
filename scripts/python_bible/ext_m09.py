"""Longer narration for module 9 (EP 81-86). Each text is added to the end of the matching text in m09.py.

Keys: intro, concept, A, mid, B, term, bug, hint. gen.py apply_ext explains where each one goes.
Rules: docs/python-bible/STE.md. The Shorts keep their own scripts.
"""
EXT = {
    81: dict(
        concept="Never do date maths by hand. Months have different lengths, and leap years add a day. "
                "The datetime module knows every rule, so let it do the counting.",
        A="Notice that printing a date gives the year first, then the month, then the day. "
          "This order sorts correctly as text, which is why programmers like it.",
        mid="Because dates never change, you can share them between parts of a program without fear.",
        B="Strptime means string parse time, and strftime means string format time. "
          "P is for parse, which reads text. F is for format, which writes text.",
        term="Change the end time to nine PM, and the difference becomes two and a half hours.",
        bug="Keep a short list of format codes near you. Percent Y is a four digit year, percent m is the month number, "
            "and percent d is the day. Capital and small letters mean different things.",
        hint="Hint: build both dates, subtract them, and print the days of the result.",
    ),
    82: dict(
        concept="Use random for games, quizzes and test data. "
                "Never use it for passwords that protect something real. The secrets module exists for that job.",
        A="Notice that the seed comes before every random call. "
          "If you move the seed below the first roll, the first roll changes on every run.",
        mid="Shuffle and sort both change a list in place, and both return None. Sample and sorted give new lists.",
        B="Ceil and floor always give whole numbers. Round keeps decimals if you ask. "
          "Choose the one that matches the question. Do I need a whole box, or the nearest value?",
        term="Change the seed to a different number, and the first four lines change. The math lines stay the same.",
        bug="Write the rule down once. Randint includes the stop. Range and randrange exclude it. "
            "When a random value surprises you, check which of the two you used.",
        hint="Hint: in a loop of four rounds, add random dot choice of the letters to a string.",
    ),
    83: dict(
        concept="These containers are all part of the standard library. No install is needed. "
                "Reach for them whenever plain dictionaries and lists start to need extra if statements.",
        A="Compare this with the counting episode. There we wrote a loop and get. Counter does the same work in one line. "
          "Knowing the long way helps you trust the short way.",
        mid="Because a Counter is a dictionary, you can read one count with square brackets, like counts of tea.",
        B="A deque is the right tool for a waiting line. People join at the back and leave from the front. "
          "A list is slow at the front, because every other item must move.",
        term="Rotate by minus one instead, and the queue turns the other way.",
        bug="Choose the container by the job. Use a deque for the two ends, and a list for slices and positions.",
        hint="Hint: call most common with the number two.",
    ),
    84: dict(
        concept="Most APIs send data in the same few shapes. A dictionary, a list of dictionaries, or a dictionary that holds lists. "
                "The nested data episode gave you every tool you need to read them.",
        A="Notice that the temperature comes back as a number, not as text. "
          "JSON keeps the difference between numbers and strings, so you can do maths with it at once.",
        mid="Print the loaded data once when you meet a new API. Look at its shape, then write the code that reads it.",
        B="The x or space trick uses a short if and else on one line. It picks one of two values. "
          "It is handy inside f-strings, where a full if statement does not fit.",
        term="Change the second item to done true, and both lines get an x.",
        bug="A good timeout is a few seconds. When it runs out, tell the user, and try again later. "
            "Never let one slow server freeze your whole program.",
        hint="Hint: load the text with json loads, then divide the sum of the scores by their len.",
    ),
    85: dict(
        concept="Pathlib is the modern way, and the os module is the older way. You see both in real code. "
                "For new code, prefer pathlib, because a Path object carries its own tools.",
        A="Notice that read text opens, reads and closes the file in one call. "
          "For small files, it saves the whole with block.",
        mid="Build paths from pieces, and your program works for every student, on every computer.",
        B="Glob uses a star as a wildcard. Star dot txt means any name that ends in dot txt. "
          "Two stars in a glob pattern search every folder inside the folder too.",
        term="Run it a second time. New dot txt already exists, and write text replaces its content.",
        bug="Path of dunder file dot parent gives the folder of the script itself. "
            "Join your file names to that folder, and the script finds its files from anywhere.",
        hint="Hint: use glob with star dot png, wrap it in sorted, and print each name.",
    ),
    86: dict(
        concept="Command line arguments make a script reusable. Instead of editing the code for each new name, "
                "you type the name when you run it.",
        A="Notice that we replaced sys dot argv only for this demo. In a real script, never assign to it. "
          "Python fills it from the command that started the script.",
        mid="Arguments with spaces need quotes in the terminal. Then the whole phrase arrives as one item.",
        B="Argparse converts the type for you. Because we wrote type equals int, args dot times is already a number. "
          "If the user types a word, argparse shows a clear error and stops.",
        term="Run the real script with dash dash help, and argparse prints the help text for you.",
        bug="Every command line tool should explain its usage. "
            "A short line such as, usage, python greet dot py, name, count, saves the user from guessing.",
        hint="Hint: loop over sys dot argv from index one onwards, and add the float of each item.",
    ),
}
