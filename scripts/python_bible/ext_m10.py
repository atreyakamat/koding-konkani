"""Longer narration for module 10 (EP 87-90). Each text is added to the end of the matching text in m10.py.

Keys: intro, concept, A, mid, B, term, bug, hint. gen.py apply_ext explains where each one goes.
Rules: docs/python-bible/STE.md. The Shorts keep their own scripts.
"""
EXT = {
    87: dict(
        concept="Write the plan as a list of short sentences. A user can add an expense. A user can see totals by category. "
                "Each sentence later becomes one function and one test.",
        A="Notice that the add function hides how the expense is stored. The caller only passes the values. "
          "If we later change the storage, the calls stay the same.",
        mid="Keep this page open while you build. When you are unsure what to write next, find the next box on the plan.",
        B="This is the counting pattern from module four, now with amounts instead of ones. "
          "Get with a default of zero starts each new category for you.",
        term="Add a third category, such as books, and the report grows by one line.",
        bug="Check every rule at the point where data enters the program. "
            "Then the rest of the code can trust that every expense is valid.",
        hint="Hint: in add expense, raise value error when the category is an empty string.",
    ),
    88: dict(
        concept="Real banking software follows the same rule. Money is stored as whole units of the smallest coin. "
                "Only the display adds the decimal point.",
        A="Notice the zero two d format in the money function. It pads the cents to two digits. "
          "Without it, one twenty and five cents shows as one twenty point five, which reads as fifty cents.",
        mid="Convert at the edges of the program. Text comes in and becomes cents. Cents go out and become text.",
        B="Load and save are the only two functions that touch the file. "
          "Everything else works with the list in memory, which keeps the code simple and fast.",
        term="Run the store program a second time, and the counts become one and two.",
        bug="Decimal reads exactly what the user typed, digit by digit. "
            "Never build a Decimal from a float, because the float already carries the error.",
        hint="Hint: return the sum of item cents for each item in the list, then pass it to money.",
    ),
    89: dict(
        concept="Write a test for every bug you fix. The point two nine test is a good example. "
                "If the bug ever comes back, the test catches it at once.",
        A="Notice that each test has a name that reads like a sentence. Test exact, test format, test rejects negative. "
          "When one fails, the name tells you what broke.",
        mid="Small tests run in less than a second, so you can run them after every change without waiting.",
        B="The header and the rows use the same widths, ten and ten. That is what makes the columns line up. "
          "Change one width, and change it everywhere.",
        term="Add an expense of fifty rupees in a new category, and the table grows by one row.",
        bug="Write the expected answer by hand, from a calculator or from the problem itself. "
            "A test that asks the code to check itself proves nothing.",
        hint="Hint: write a test method that compares money of five with the text zero point zero five.",
    ),
    90: dict(
        concept="Keep coding a little every day. Twenty minutes daily teaches more than one long session a week. "
                "Read other people's code too, and ask how they solved each problem.",
        A="Notice how each line uses something from a different module of this course. "
          "Read it slowly, and name the episode where you met each tool.",
        mid="Whatever road you choose, the basics stay the same. Variables, loops, functions and data structures come with you everywhere.",
        B="Look at the size of this program. Ten lines, and it uses a list, a loop, enumerate and a string. "
          "Small programs like this are where every big project begins.",
        term="Add your own next step to the list, and run it again.",
        bug="This bug appeared earlier in the course, and here it is again. Programmers meet the same bugs many times. "
            "Recognising them quickly is a sign of real progress.",
        hint="Hint: choose something you use every week, like a study timer or a shopping list.",
    ),
}
