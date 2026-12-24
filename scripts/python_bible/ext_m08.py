"""Longer narration for module 8 (EP 73-80). Each text is added to the end of the matching text in m08.py.

Keys: intro, concept, A, mid, B, term, bug, hint. gen.py apply_ext explains where each one goes.
Rules: docs/python-bible/STE.md. The Shorts keep their own scripts.
"""
EXT = {
    73: dict(
        concept="Lists, strings, tuples, dictionaries, sets and files are all iterables. "
                "That is why one for loop works with all of them.",
        A="Notice that each next call remembers where the last one stopped. "
          "The iterator holds a position, and that position only moves forward.",
        mid="You can make two iterators from one list. Each one keeps its own position, so they never disturb each other.",
        B="The two dunder methods are the whole iterator contract. Iter returns the iterator, and next gives the next value. "
          "Any class with these two methods works in a for loop.",
        term="Change the start to ten, and the list counts down from ten.",
        bug="Think of the ticket roll again. Once the tickets are gone, the roll is empty. "
            "A list is different, because every loop asks the list for a brand new roll.",
        hint="Hint: call iter on the string once, then call next three times, and catch the error after that.",
    ),
    74: dict(
        concept="Generators replace most iterator classes. The pause and resume work happens for you. "
                "You write a normal function, and yield does the rest.",
        A="Notice the order of the output. Made it prints before start. "
          "That proves that calling countdown ran nothing at all. The first next started the body.",
        mid="Because the local variables stay alive, a generator remembers its place without any self dot attributes.",
        B="Naturals never ends, yet the program finishes. Squares stops asking for numbers once it passes the limit. "
          "Lazy values make endless sources safe, as long as somebody stops asking.",
        term="Change the limit to three, and the list holds only one, four and nine.",
        bug="Generators behave like the iterators from the last episode. Each one is a single pass. "
            "A function call is cheap, so make a new generator whenever you need another pass.",
        hint="Hint: loop from zero to limit plus one, and yield the numbers that have no remainder when divided by two.",
    ),
    75: dict(
        concept="Use a list when you need the values more than once, or need an index. "
                "Use a generator expression when you read the values once, often inside sum, max, any or all.",
        A="Notice line five. Sum used up squares gen. Call sum on it again, and the answer is zero. "
          "The list on line two can be used again and again.",
        mid="Memory matters with big data. A list of a million squares fills memory. A generator holds one value at a time.",
        B="Any and all stop as soon as they know the answer. This is called short circuit. "
          "With a long list, that saves much work.",
        term="Add the word coconut, and the total grows to twenty two.",
        bug="The printed text is only a description of the generator. "
            "To look at the values while you test, turn them into a list once, and print that list.",
        hint="Hint: write sum of n times n, for n in range one to eleven, if n is even.",
    ),
    76: dict(
        concept="Decorators keep extra jobs out of your main code. Timing, logging and access checks are common examples. "
                "You write the extra job once, and put it on any function with one line.",
        A="Notice that the decorator runs once, when Python reads the def. "
          "The wrapper runs every time you call hello. Those are two different moments.",
        mid="The at sign is only a shortcut. Hello equals shout of hello does exactly the same thing.",
        B="Star args and star star kwargs let the wrapper accept any arguments. "
          "So one decorator works with functions of any shape, with one parameter or with ten.",
        term="Call add with ten and twenty, and the log line shows thirty.",
        bug="Wraps is itself a decorator, used on the wrapper. "
            "Put it on every wrapper you write, and debugging stays easy.",
        hint="Hint: set wrapper dot calls to zero before you return the wrapper, and add one inside the wrapper.",
    ),
    77: dict(
        concept="You use decorators with arguments more often than you write them. Web tools and test tools are full of them. "
                "Knowing the three levels lets you read that code with confidence.",
        A="Notice the underscore in the loop. It is a name for a value we do not need. "
          "We only want the loop to run times times, so the number itself is never used.",
        mid="Count the brackets in the at line. Repeat with brackets means a decorator factory. Repeat without brackets means a plain decorator.",
        B="This pattern is a guard. The wrapper decides whether the real function may run at all. "
          "The protected function stays short, because the check lives in the decorator.",
        term="Call delete all with the word Admin with a capital A, and it is denied. The check is exact.",
        bug="The error message names func, which points straight at the missing level. "
            "When a decorator takes settings, always write three defs, one inside the other.",
        hint="Hint: the wrapper calls func, makes the result upper case, and prints it n times.",
    ),
    78: dict(
        concept="Use a context manager whenever something must be undone. Open and close, lock and unlock, start and stop a timer. "
                "The with statement makes the second step automatic.",
        A="Notice that exit receives three values about any error. Here they are all None, because the block ran without an error. "
          "If an error happens, they describe it.",
        mid="Put every cleanup step in exit or after the yield. Then no early return or error can skip it.",
        B="The try and finally around the yield is important. Without finally, an error inside the block skips the closing tag. "
          "With it, the closing tag always prints.",
        term="Nest one tag inside another, and the tags close in the opposite order.",
        bug="Return True from exit only when you truly handle the error. "
            "In almost every case, letting the error continue is the right choice.",
        hint="Hint: print the dashes in enter and in exit, and return self from enter.",
    ),
    79: dict(
        concept="Hints and dataclasses work well together. A dataclass is often the quickest way to make a record type, "
                "like a student, a book or a point.",
        A="Notice the last line. Python happily repeats the letter a three times, although the hint says float. "
          "An editor with type checking marks this line in red before you even run it.",
        mid="Add hints to every function you share with other people. They make the code explain itself.",
        B="Compare this class with the Student classes from the last module. "
            "We wrote no init, no repr and no eq, and the dataclass still has all three.",
        term="Add a second tag to Asha, and the equality check becomes False.",
        bug="The dataclass catches this bug for lists, dictionaries and sets. "
            "A plain class does not, which is one more reason to use dataclasses for simple records.",
        hint="Hint: give price a default of zero, and print the book to see the automatic repr.",
    ),
    80: dict(
        concept="Write tests for the cases that matter. A normal value, an edge value, and a value that should fail. "
                "Three small tests catch most bugs.",
        A="Notice that a passing assert prints nothing at all. Silence means success. "
          "Only a failing claim makes noise, and that noise points at the exact line.",
        mid="Run your tests after every change. The faster they run, the more often you run them.",
        B="Each test method checks one thing and has a clear name. "
          "When a test fails, its name tells you what broke before you read any code.",
        term="Change add to return a minus b, run the tests, and see them fail.",
        bug="Never test floats with double equals. Is close from the math module compares with a small tolerance. "
            "Pytest offers a similar helper called approx.",
        hint="Hint: write assert double of four equals equals eight, then put the same check in a test method.",
    ),
}
