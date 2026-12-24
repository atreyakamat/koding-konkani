"""Longer narration for module 1 (EP 5-12). Each text is added to the end of the matching text in m01.py.

Keys: intro, concept, A, mid, B, term, bug, hint. gen.py apply_ext explains where each one goes.
Rules: docs/python-bible/STE.md. The Shorts keep their own scripts.
"""
EXT = {
    5: dict(
        concept="Pick names that tell a story. Write visitors, not v. When you read the code next week, the name explains itself. "
                "Python programmers join words with an underscore, like beach name. That style is called snake case.",
        A="Notice line three. The name visitors is on both sides of the equals sign. "
          "Python always works out the right side first. Then it moves the tag to the answer. "
          "So the old value helps to make the new value.",
        mid="Two names can also point at the same object. That is normal, and it saves memory. "
            "We come back to this picture when we meet lists.",
        B="Most languages need a third name to swap two values. Python does not. "
          "Python packs the right side into a pair, and then unpacks it into the two names on the left.",
        term="Try it yourself. Add a third name and print all three.",
        bug="Name errors are common, and they are easy to fix. Read the last line of the message. "
            "It tells you which name Python could not find. Then look for a typing mistake, or a line in the wrong order.",
        hint="Hint: use one line with a comma on each side of the equals sign.",
    ),
    6: dict(
        concept="You never write the type yourself. Python looks at the value and picks the type for you. "
                "A number with a decimal point becomes a float. A number without one becomes an int.",
        A="Notice that type does not print the value. It prints the class of the object, int or float. "
          "Use type whenever a result surprises you. It shows you what Python really holds.",
        mid="An int in Python can grow as big as you need. There is no top limit for whole numbers. "
            "A float has a limit, but it is far bigger than any price in a shop.",
        B="Use round only to show a number. Keep the full value for the next sum. "
          "If you round in the middle of a long calculation, the small errors add up.",
        term="Change the four to three, run it again, and see how many decimal places appear.",
        bug="The same thing happens in every language, so it is worth knowing. "
            "Never compare two floats with double equals. Round both first, or check that they are very close.",
        hint="Hint: divide by three, then use round with two places.",
    ),
    7: dict(
        concept="Choose one quote style and keep it. Most Python code uses double quotes. "
                "A string can also be empty, with nothing between the quotes. Its length is zero.",
        A="Notice that the space after the comma is inside the quotes. Python never adds a space when you join with plus. "
          "If you forget it, the words run together. Read your joins out loud to catch this.",
        mid="Because strings never change, two names can safely share one string. "
            "Nobody can change it under the other name.",
        B="There is a second way to put a quote inside text. Put a backslash in front of it. "
          "The backslash tells Python that the next character is part of the text. "
          "Most people find the other quote style easier to read.",
        term="Count the characters yourself, one by one. Spaces count too.",
        bug="This error protects you. Python does not know whether you mean text or maths, so it stops and asks you to choose. "
            "Use str to turn a number into text, or use an f-string, which you meet in three episodes.",
        hint="Hint: put a string with one space between the two names when you join them.",
    ),
    8: dict(
        concept="The text inside the brackets is called the prompt. A good prompt tells the user exactly what to type. "
                "End it with a space, so the answer does not touch the question.",
        A="Notice that the program stops at each input line. Nothing else happens until the user presses Enter. "
          "That is why the questions come one at a time, in order.",
        mid="Python keeps the answer exactly as the user types it. Extra spaces stay too. "
            "Later we learn the strip method, which removes spaces from both ends.",
        B="Try this program with a number. Type five, and you get fifty five. "
          "That proves the answer is text. The star repeats the characters. It does not multiply a number.",
        term="Run it a few times with different words. The length changes each time.",
        bug="This bug gives no error message, so it is easy to miss. The program runs and prints a wrong answer. "
            "Always test your program with real numbers, and check the result with a calculator.",
        hint="Hint: use two input lines, then one print line with both names.",
    ),
    9: dict(
        concept="Python follows the maths order you know from school. Powers go first. Then times and divide. Plus and minus go last. "
                "Use brackets when you want a different order, or when the line looks unclear.",
        A="Look again at the single slash and the double slash. They look alike, but they do different jobs. "
          "The single slash gives an exact answer as a float. The double slash gives the whole part only, as an int.",
        mid="Every operator makes a new object. The name total still points at seventeen. "
            "None of the sums changed it, because we never tied total to a new value.",
        B="The remainder operator has many uses. It tells you if a number is even, because an even number has remainder zero. "
          "It also wraps a clock. Thirteen hours remainder twelve gives one o'clock.",
        term="Change the students to fifty, run it again, and predict the answer first.",
        bug="Quiet bugs are the hardest kind. The program runs, but the answer is wrong. "
            "So always check one result by hand. If two to the power three is not eight, look at the operator.",
        hint="Hint: use double slash for the full vans and percent for the people left over.",
    ),
    10: dict(
        concept="Inside the curly brackets you can put any value. A name, a sum, or a function call all work. "
                "Python works out the value, turns it into text, and puts it in the gap.",
        A="Compare the last two lines. The values are the same, but the second line has the format. "
          "Money looks better with exactly two decimal places. Use this format for every price you print.",
        mid="This is why f-strings are safe to use. They read your values, but they never change them.",
        B="The less than and greater than signs set the alignment. Text usually goes on the left, and numbers on the right. "
          "Then the decimal points line up in one column, like on a real bill.",
        term="Change the item name to a longer one, and see the columns stay in line.",
        bug="This bug shows no error, so look at the output carefully. "
            "Every f-string needs the f directly before the first quote, with no space between them.",
        hint="Hint: multiply price by qty inside the curly brackets, then add the two decimal format.",
    ),
    11: dict(
        concept="There are six comparison operators. Equal and not equal. Less than and greater than. "
                "And the two versions with or equal. Each one gives back True or False.",
        A="Notice that we saved the answer in a name called adult. A good name for a boolean reads like a yes or no question. "
          "Is adult? Is open? Has ticket? Then your code reads like plain English.",
        mid="Behind the scenes, True acts like the number one, and False acts like zero. "
            "You rarely need this, but it explains some surprising sums.",
        B="Python compares text one character at a time. A capital P and a small p are different characters. "
            "When you compare text that a user types, change both sides to small letters first.",
        term="Change the text on line three to Palolem with a capital P, and the middle answer becomes True.",
        bug="Read the error message from the bottom up. The last line names the problem, and the small arrow points at the exact place. "
            "Here the arrow points at the single equals sign.",
        hint="Hint: put each comparison inside a print call.",
    ),
    12: dict(
        concept="Conversion works in both directions. The str function can turn any value into text. "
                "But int and float only accept text that looks like a number.",
        A="Notice the float result, seven point zero. A float times an int gives a float, even when the answer is whole. "
          "And the int function also cuts the decimal part from a float. So int of three point nine is three.",
        mid="Conversion never changes the old object. It always makes a new one. "
            "So keep the name you need, and use it in the next line.",
        B="This line nests one call inside another. Python always runs the inner call first. "
          "Read nested calls from the inside out, and they become easy.",
        term="Type a word instead of a number, and see what happens. That is the bug of the day.",
        bug="Spaces at the ends are fine, because int ignores them. A decimal point is not fine for int. "
            "Use float when the user may type decimals. Later we learn how to catch this error politely.",
        hint="Hint: wrap input in int, then multiply the result by two.",
    ),
}
