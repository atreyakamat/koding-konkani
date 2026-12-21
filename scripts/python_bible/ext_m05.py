"""Longer narration for module 5 (EP 41-50). Each text is added to the end of the matching text in m05.py.

Keys: intro, concept, A, mid, B, term, bug, hint. gen.py apply_ext explains where each one goes.
Rules: docs/python-bible/STE.md. The Shorts keep their own scripts.
"""
EXT = {
    41: dict(
        concept="Name a function with a verb, because a function does something. Greet, print bill and check password are good names. "
                "Use small letters and underscores, like any other name.",
        A="Notice the indent again. Every line of the body sits four spaces in. "
          "The first line back at the left edge ends the function, and it is not part of the body.",
        mid="Python must read the def before the call. So define your functions near the top of the file, and call them below.",
        B="Change the line function to print twenty dashes, and both lines of the banner change together. "
          "That is the real power of functions. One change in one place fixes every use.",
        term="Call title a second time, and the whole banner prints twice.",
        bug="Look at the call. It needs the brackets, even when there are no values to pass. "
            "The name without brackets only refers to the function, and it does not run it.",
        hint="Hint: write def welcome with two print lines in the body, then call it on three lines.",
    ),
    42: dict(
        concept="A function can have many parameters, or none. A return ends the function at once. "
                "Any line after the return in the same block never runs.",
        A="Notice the difference between lines four and five. Line four saves the answer in a name first. "
          "Line five uses the call directly. Both are fine. Save the answer when you need it more than once.",
        mid="Parameters are local to the function. They appear when the call starts and disappear when it ends.",
        B="The order of the arguments matters here. Width gets the first value and height gets the second. "
          "For area the order does not change the answer, but for many functions it does.",
        term="Call area with a width of ten and a height of ten, and you get one hundred.",
        bug="A simple rule helps. A function that calculates something should return it. "
            "Let the caller decide whether to print it, save it, or use it in a sum.",
        hint="Hint: the body is one line, return a plus b.",
    ),
    43: dict(
        concept="Defaults make a function easier to call. Put the common choice in the def line. "
                "Then most calls stay short, and the rare calls can still change it.",
        A="The third call reads almost like a sentence. Greeting equals Hi, name equals Maya. "
          "When a function has many parameters, keyword arguments stop you mixing them up.",
        mid="Python checks these rules when it reads the def line. A default before a plain parameter is a syntax error.",
        B="Power of five uses the default and gives a square. The same function also gives cubes and higher powers. "
          "One default turns one function into a family of tools.",
        term="Call power with base ten and no exp, and you get one hundred.",
        bug="Numbers, strings and None are safe defaults, because they never change. "
            "Lists and dictionaries can change, so one shared default collects every call.",
        hint="Hint: put place equals Goa as the second parameter, and call welcome once with a different place.",
    ),
    44: dict(
        concept="You meet these stars in real libraries all the time. The print function itself takes star args. "
                "That is why print accepts any number of values.",
        A="Notice the empty call on line five. The function still works, because sum of an empty tuple is zero. "
          "Always test a star function with no values, one value, and many values.",
        mid="Use the star in a call when your values are already in a list. It saves you from writing each index by hand.",
        B="Inside the function, info is an ordinary dictionary. So you can use get, keys and in, as usual. "
          "The double star only changes how the values arrive.",
        term="Add a third named value, like beach equals Baga, and the loop prints three lines.",
        bug="The error message names the missing parameters, which is a strong clue. "
            "When a call is two arguments short, check whether a list needs a star in front of it.",
        hint="Hint: divide sum of marks by len of marks.",
    ),
    45: dict(
        concept="Local names are a good thing. Two functions can each use a name like total, and they never clash. "
                "Each call gets its own fresh set of local names.",
        A="Notice that both names print, but they are different objects. "
          "The local level wins inside the function, because Python looks there first.",
        mid="Each call starts with no local names. So a function cannot remember a local value from its last call.",
        B="Global names make programs hard to follow, because any function can change them. "
          "A cleaner version of this program takes count as a parameter, and returns the new count.",
        term="Call add one a third time, and the count becomes three.",
        bug="Python decides which names are local before the function runs. "
            "One assignment anywhere in the body makes that name local in the whole body.",
        hint="Hint: write global score as the first line of the function body.",
    ),
    46: dict(
        concept="Use a lambda only for short rules that fit on one line. If the rule needs a name or more than one line, write a def. "
                "A named function is easier to test and to read.",
        A="Notice that line one ties a lambda to a name. That works, but most programmers prefer def for named functions. "
          "Lambdas shine in lines four and five, where they are used once and never named.",
        mid="A list comprehension can do the same jobs as map and filter. Choose the version that reads more clearly to you.",
        B="Key functions often look like this. The lambda takes one item and returns the thing to compare. "
          "Sorted calls it once for each item, then sorts by those results.",
        term="Add the word kiwi. It ends in i, so it comes last.",
        bug="A lazy object also runs out. Once you read all its values, a second read gives nothing. "
            "So wrap it in list once, and keep that list in a name.",
        hint="Hint: the lambda is n times n, and map takes it with the list.",
    ),
    47: dict(
        concept="Every recursive function has the same two parts. A base case that answers at once. "
                "And a recursive case that calls the function on a smaller problem.",
        A="Notice that each call has its own n. Five, four, three, two and one all exist at the same time, each in its own call. "
          "That is why recursion uses more memory than a loop.",
        mid="Draw the stack on paper for small values. It is the best way to understand a recursive function.",
        B="The print comes before the recursive call here. So the numbers print on the way down. "
          "Move the print after the call, and the numbers print in the opposite order, one, two, three.",
        term="Call countdown with five, and you hear a longer countdown.",
        bug="Always ask two questions about a recursive function. Does every call get closer to the base case? "
            "And does the base case really return without another call?",
        hint="Hint: the base case is n equals one, and the recursive case is n plus total of n minus one.",
    ),
    48: dict(
        concept="Write the docstring as one short sentence that starts with a verb. Return the area of a rectangle. "
                "Longer docstrings can add lines that explain the parameters.",
        A="Notice that we passed four, an int, where the hint says float. Python accepts it. "
          "An int is fine wherever a float is expected, and the answer is still a float.",
        mid="Many teams require hints and docstrings on every function. They act as documentation that lives inside the code.",
        B="The help function also reads docstrings. Type help of greet in the Python shell, and you see the signature and the docstring together. "
          "This works for every function in Python.",
        term="Change the two to three, and Hi Asha prints three times.",
        bug="Tools such as mypy read the hints and report wrong types before the program runs. "
            "Python itself stays flexible, and the checker catches the mistakes.",
        hint="Hint: write the docstring on the line right after the def line.",
    ),
    49: dict(
        concept="You already used this idea. Sorted with key equals len passes the len function to sorted. "
                "Map and filter take functions too. Now you can write such functions yourself.",
        A="Notice that apply never knows which function it gets. It only calls func of value. "
          "So you can add a third function later, and apply works with it at once.",
        mid="Read the brackets carefully in every line. They decide whether you pass a function or run it.",
        B="The inner function remembers k even after make adder returns. This memory is called a closure. "
          "Each call to make adder creates a new add with its own k.",
        term="Make an adder for one hundred, and call it with one. You get one hundred one.",
        bug="The message says a required argument is missing, which feels strange because we gave five to apply. "
            "But double ran first, with nothing at all. The brackets triggered the call too early.",
        hint="Hint: inside apply twice, call f on x, then call f again on that result.",
    ),
    50: dict(
        concept="Keep the maths and the talking apart. The calculate function only calculates. "
                "The loop handles the user. Then you can test calculate on its own, without typing anything.",
        A="Notice the else at the end of the ladder. An unknown operator returns None instead of crashing. "
          "The loop prints None, which tells the user that the operator was not understood.",
        mid="This split is the most important lesson of the module. Each function has one job.",
        B="A dictionary of functions is a common pattern in larger programs. It is often called a dispatch table. "
          "The key chooses the function, and the call runs it.",
        term="In this run we typed six star seven, then six slash two, then q to quit.",
        bug="Guard the slash branch with an if before the division. "
            "Then the calculator prints a message and asks again, instead of stopping.",
        hint="Hint: add one more elif to calculate, before the else.",
    ),
}
