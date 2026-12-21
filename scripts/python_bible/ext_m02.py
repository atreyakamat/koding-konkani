"""Longer narration for module 2 (EP 13-22). Each text is added to the end of the matching text in m02.py.

Keys: intro, concept, A, mid, B, term, bug, hint. gen.py apply_ext explains where each one goes.
Rules: docs/python-bible/STE.md. The Shorts keep their own scripts.
"""
EXT = {
    13: dict(
        concept="Python uses the indent to know which lines belong to the block. Most programmers use four spaces. "
                "Other languages use curly brackets for this job. In Python, the spaces are the brackets.",
        A="Notice that else has no condition of its own. It catches every case that the if did not catch. "
          "So the program always prints exactly one of the two messages, and then the last line.",
        mid="Draw a small map like this when a decision confuses you. "
            "Put your finger on the start, answer the question, and follow one arrow.",
        B="Edge values are where most bugs hide. Here forty is the edge. Test thirty nine, forty and forty one. "
          "If all three give the right answer, the condition is correct.",
        term="Change marks to forty and run it again. Now Pass prints.",
        bug="Python reads the whole file before it runs any line. So a missing colon stops the program before the first print. "
            "Fix one error at a time, from the top of the file down.",
        hint="Hint: use less than five hundred as the condition, and put Expensive in the else block.",
    ),
    14: dict(
        concept="You can use as many elif lines as you need. Else is optional, but it is a good habit. "
                "It catches every value that you did not plan for.",
        A="Notice that each rung only needs one test. When Python reaches the sixty test, it already knows the marks are below seventy five. "
          "The order of the ladder does that work for you.",
        mid="Python checks the conditions only until one is True. The other branches never run, so their lines never tie a name.",
        B="Read the ladder from top to bottom, and say each age range out loud. Under five, five to seventeen, eighteen to fifty nine, and sixty and over. "
          "Every age fits exactly one rung.",
        term="Try other ages, like three, twelve and forty. Each one lands on a different rung.",
        bug="This bug gives no error, so test one value for each rung. "
            "If a top grade prints the wrong letter, look at the order of the rungs first.",
        hint="Hint: check below fifteen first, then below thirty, and put Hot in the else block.",
    ),
    15: dict(
        concept="Python checks the left side first. If the answer is already clear, it skips the right side. "
                "With and, a False on the left is enough. With or, a True on the left is enough.",
        A="Notice line three. We wrote has ticket on its own, without double equals True. "
          "A boolean is already True or False, so the comparison adds nothing.",
        mid="Use this list to read conditions quickly. If a value is empty or zero, an if treats it as False.",
        B="This short form is very common. Write if name, and Python asks whether the name holds any text. "
          "It is shorter than comparing with empty quotes, and it reads like plain English.",
        term="Put your own name between the quotes on line one, and run it again. Now Hello prints.",
        bug="This bug runs without any error, which makes it dangerous. "
            "Each side of or must be a full condition. Read each side on its own, and ask, is this a complete question?",
        hint="Hint: join the two age tests with or, and put Pay in the else block.",
    ),
    16: dict(
        concept="A while loop is the right tool when you do not know the number of rounds in advance. "
                "For example, keep asking until the user types a correct password.",
        A="Trace the loop with your finger. Count is one, two, three. Then count becomes four, and the condition is False. "
          "So the body runs exactly three times.",
        mid="Each round, the old number loses its tag, and Python tidies it away. Only the current value stays in memory.",
        B="Notice that the loop can run past the target. The savings jump from one hundred ninety to two hundred twenty. "
          "A while loop checks only at the start of each round, never in the middle.",
        term="Change the weekly saving to fifty, and predict the weeks before you run it.",
        bug="Control C works in almost every terminal. Learn it now, because every programmer writes an endless loop sooner or later. "
            "Before you run a while loop, find the line that changes the condition.",
        hint="Hint: start a counter at one, and add one at the end of each round.",
    ),
    17: dict(
        concept="Use a for loop when you know how many rounds you need, or when you walk through a collection. "
                "Use a while loop when you wait for something to happen.",
        A="The name i is a tradition for a loop counter. You can choose any name. "
          "A clear name, like step or day, makes the loop easier to read.",
        mid="Because the name stays, you can print it after the loop to check the last value. This is useful when you look for bugs.",
        B="Range can take a third number too, the step. Range of zero, ten, two gives the even numbers zero to eight. "
          "A negative step counts down.",
        term="Change the five to seven, and you get the seven times table.",
        bug="Remember the rule with a simple sum. The stop minus the start is the number of values. "
            "Six minus one is five, so range of one, six gives five numbers.",
        hint="Hint: start the range at one, and make the stop one more than ten.",
    ),
    18: dict(
        concept="Use these tools with care. A loop with many breaks is hard to read. "
                "One break with a clear reason is fine, and it often makes the code shorter.",
        A="Notice the order inside the loop. The if comes first, so the break happens before the print. "
          "That is why the output shows one, two and three, and then the stop message.",
        mid="This is another reason to keep the loop name after the loop. It tells you exactly where the loop ended.",
        B="The loop else is rare in other languages. Think of it as, no break happened. "
          "It is useful in a search. If the loop finds the item, it breaks. If it never finds it, the else says so.",
        term="Add a break when n is three, and the else line no longer prints.",
        bug="A for loop moves to the next value by itself, so continue is safe there. "
            "A while loop needs your update line, so keep that line above any continue.",
        hint="Hint: put an if with break at the top of the loop body.",
    ),
    19: dict(
        concept="Count the rounds to understand a nested loop. Multiply the outer rounds by the inner rounds. "
                "Two rows and three columns give six rounds in total.",
        A="Notice the two indent levels. The inner for is indented once. The print is indented twice. "
          "Each indent level means, this line belongs to the loop above it.",
        mid="Tables, seating plans and game boards all use this same pattern. Rows on the outside, columns on the inside.",
        B="The trick is that the inner range uses row. So the inner loop grows longer on each new row. "
          "Change the inner range to a fixed number, and you get a rectangle instead of a triangle.",
        term="Change the five to seven, and the triangle grows to six rows.",
        bug="Each argument of print has a job. End decides what print adds at the end of the line. "
            "The normal end is a new line, and you can change it to any text you like.",
        hint="Hint: use range of three for both loops, and an empty print after each row.",
    ),
    20: dict(
        concept="Match is a good choice when you compare one value with fixed options, like menu numbers or commands. "
                "For ranges, like marks above ninety, an elif ladder is still the better tool.",
        A="Notice that each case has a colon and an indented block, just like if. "
          "And there is no else here. Case underscore does the same job.",
        mid="Choose the tool that makes the code easiest to read. For exact values, match usually wins.",
        B="The case lines can also hold text. Python compares the text exactly, so capital letters matter here too. "
          "A user who types sat with a small s lands in the catch-all.",
        term="Change the day to Mon, and Weekday prints instead.",
        bug="Make it a habit. Every match ends with case underscore, even when you think you covered every value. "
            "Users type surprising things.",
        hint="Hint: write case one, case two and case three, and finish with case underscore.",
    ),
    21: dict(
        concept="When you write a new loop, ask which pattern it is. Am I adding, counting, or looking for something? "
                "The answer tells you which name to start before the loop.",
        A="This total is the sum of one to five. You can check it by hand. One plus two plus three plus four plus five is fifteen. "
          "Always check the first version of a loop with small numbers.",
        mid="This is why the starting line matters. The loop needs an old total to make the first new one.",
        B="Notice the two separate ifs. Both checks run in every round. "
          "With elif, the second check runs only when the first is False, and the flag can miss fifteen.",
        term="Change the twenty one to thirty one. Now the counter finds ten multiples.",
        bug="The fix is always the same. Ask which lines run once, and which lines run every round. "
            "Start values run once, so they go above the loop.",
        hint="Hint: start the total at zero before the loop, and use range of one, eleven.",
    ),
    22: dict(
        concept="Big programs are built from small, known parts. Before you code, write the steps in plain English. "
                "Then turn each step into one or two lines of Python.",
        A="The while True loop is common in games and menus. It has no end of its own. "
          "The break inside the else block is the only way out. So check that every game can reach that break.",
        mid="Each box in the flow is one part of the code. The arrow back to the question is the while loop.",
        B="A seed is like the starting page in a book of random numbers. The same page gives the same numbers. "
          "Real games leave the seed out, so each game is new.",
        term="Remove the seed line, and run the program a few times. The numbers now change.",
        bug="This bug appears in almost every first game. Convert user input as soon as you read it, on the same line. "
            "Then the rest of the program can trust the type.",
        hint="Hint: stop the loop when tries reaches five, and print the secret before you break.",
    ),
}
