"""Longer narration for module 7 (EP 61-72). Each text is added to the end of the matching text in m07.py.

Keys: intro, concept, A, mid, B, term, bug, hint. gen.py apply_ext explains where each one goes.
Rules: docs/python-bible/STE.md. The Shorts keep their own scripts.
"""
EXT = {
    61: dict(
        concept="You already use objects every day in Python. A string is an object, and upper is one of its actions. "
                "Now you learn to design your own types.",
        A="Notice the index trick on line five. We find the best mark, then use its position to find the name. "
          "That only works while both lists keep the same order.",
        mid="Bundle data that belongs together. That one rule prevents a whole family of bugs.",
        B="Class names use capital letters at the start of each word, like Student or BankAccount. "
          "That style tells a reader at once that the name is a blueprint, not a plain value.",
        term="Add a third student called c, and print it on a third line.",
        bug="Sorting one list but not the other is easy to do by accident. "
            "With objects, you sort the students themselves, and each name keeps its own marks.",
        hint="Hint: use pass in the class, then set title and price on each object.",
    ),
    62: dict(
        concept="Self is only a name, but every Python programmer uses it. Keep the habit. "
                "Another name works, but it confuses every reader.",
        A="Notice line seven. D1 dot bark with empty brackets. Python turns this into Dog dot bark of d1. "
          "That is where self comes from.",
        mid="Each object carries its own data, but the methods live once, in the class. Every dog shares one bark method.",
        B="The hit method must run before add, because add reads self dot count. "
          "If you call add first, the count does not exist yet. The next episode fixes this with a special method.",
        term="Call add a third time on c, and the first count becomes three.",
        bug="The message says zero arguments, but one was given. The one is the object itself. "
            "So when a method gets one argument too many, look for a missing self.",
        hint="Hint: give the meow method a self parameter.",
    ),
    63: dict(
        concept="Init is the best place to set every attribute an object needs. "
                "Then every object starts complete, and no method finds a missing attribute.",
        A="Notice that self dot name and the parameter name are two different names. "
          "The parameter lives only during init. Self dot name stays on the object for its whole life.",
        mid="Each object gets its own copy of every attribute. That is why changing Asha's marks left Ravi's marks alone.",
        B="Defaults work in init exactly as they do in any function. "
          "Here a rectangle with one number becomes a strip, one unit high.",
        term="Build a rectangle of six by six, and its area is thirty six.",
        bug="Read every line of init and check that it starts with self dot. "
            "A single missing self dot leaves the object without that attribute.",
        hint="Hint: discount returns the price times one hundred minus percent, divided by one hundred.",
    ),
    64: dict(
        concept="Good methods protect the object. Withdraw refuses to take more than the balance. "
                "The rest of the program never has to check this rule again.",
        A="Notice that withdraw returns True or False. The caller can then decide what to tell the user. "
          "The method changes the object and also reports whether it worked.",
        mid="Change the balance only through the methods. Then every rule, like the check in withdraw, always runs.",
        B="Describe calls to fahrenheit through self. Methods can use each other like this. "
          "Small methods that call each other keep each method short and easy to test.",
        term="Try a temperature of thirty seven, which is body heat. It gives ninety eight point six.",
        bug="Without brackets you get the method, not its result. This is the same rule as with plain functions. "
            "Brackets mean, run it now.",
        hint="Hint: add an if at the top of deposit that returns False when the amount is zero or less.",
    ),
    65: dict(
        concept="A simple rule keeps you safe. Put constants that every object shares in the class body. "
                "Put everything that belongs to one object in init, with self dot.",
        A="Notice line nine. Self dot tricks finds no tricks on the dog itself, so Python looks in the class. "
          "It finds the one shared list, and appends to it.",
        mid="This is the same aliasing idea from the copying lists episode, now hidden inside a class.",
        B="The only change is one line. Self dot tricks equals an empty list, inside init. "
          "Init runs once for each new dog, so each dog gets a fresh list.",
        term="Add a third dog that learns nothing, and its list prints as empty brackets.",
        bug="Look for lists and dictionaries in the class body. Each one is shared by every object. "
            "If an object should own its data, move that line into init.",
        hint="Hint: create the grades list inside init with self dot.",
    ),
    66: dict(
        concept="Both methods must return a string. They never print. "
                "Python calls them for you whenever it needs to show the object.",
        A="Notice the f-strings inside both methods. They read the attributes of this point and build the text. "
          "If x changes later, the description changes too.",
        mid="Write a repr for every class you make. It saves time when you look for bugs.",
        B="The exclamation r inside the curly brackets is a small format trick. "
          "It shows the title with its quotes, so a reader can see that the title is a string.",
        term="Make a second book called Goa and add it to the list. Both books print.",
        bug="The memory address changes on every run, so never use it in a test. "
            "A repr method gives stable text that you can compare.",
        hint="Hint: return an f-string with self dot name, a colon, a space and self dot marks.",
    ),
    67: dict(
        concept="Inheritance reads as an is a relationship. A dog is an animal, so Dog can inherit from Animal. "
                "If the sentence sounds wrong, inheritance is probably the wrong tool.",
        A="Notice that Dog never defines eat. Python looks for eat in Dog, does not find it, and looks in Animal. "
          "That search is the whole trick of inheritance.",
        mid="Keep the tree shallow. One or two levels are easy to follow. Deep family trees become hard to read.",
        B="Isinstance is the safe way to check a type. It also says True for parent classes. "
          "Comparing type of d with Animal says False, because the exact type is Dog.",
        term="Build a cat and ask isinstance with Animal. The answer is True.",
        bug="The child's init replaces the parent's init completely. "
            "So any child with its own init must call super dot init, usually on the first line.",
        hint="Hint: write class Cat with Animal in brackets, and add a meow method.",
    ),
    68: dict(
        concept="Override a method when the child does the same job in its own way. "
                "Keep the same name and the same parameters, so code that uses the parent also works with the child.",
        A="Notice the fish. It has no speak method, and still answers. "
          "A child only overrides what it needs, and inherits the rest.",
        mid="Because of this search order, a loop over many animals can call speak on each one. Each animal answers in its own way.",
        B="Super returns a helper that looks in the parent class. Super dot greet runs the parent's greet with the same self. "
          "Then the child adds its own part.",
        term="Make a third class that inherits from LoudGreeter, and it shouts too.",
        bug="Super is shorter and safer than the class name. "
            "If you later rename the parent, super still finds it, and your code keeps working.",
        hint="Hint: in the child's speak, call super dot speak, then add the word Woof to its answer.",
    ),
    69: dict(
        concept="Duck typing keeps Python code short. You never need a long chain of if statements that ask about the class. "
                "Each object brings its own behaviour.",
        A="Notice that the loop never asks whether a shape is a square or a circle. It only calls area. "
          "To add a new shape later, you write a new class, and the loop stays the same.",
        mid="Agree on method names across your classes. When every shape uses the name area, any loop can use any shape.",
        B="Hasattr asks a polite question before a risky call. It returns True or False and never raises an error. "
          "Use it when objects may or may not support a method.",
        term="Add a cat that says Meow, and talk works with it at once.",
        bug="Read the attribute error carefully. It names the class and the missing method. "
            "Then either add the method, or rename the existing one to match.",
        hint="Hint: area of a triangle is half of base times height.",
    ),
    70: dict(
        concept="Python trusts programmers, so the underscore is only a promise, not a lock. "
                "Properties add a real check, and they keep the simple dot syntax for the user of the class.",
        A="Notice that grade has no stored value at all. A property can compute its answer from other attributes. "
          "So the grade can never disagree with the marks.",
        mid="Start with plain attributes. Add a property later, when you need a rule. The code that uses the class does not change.",
        B="Look at line three. Even init goes through the setter, because it assigns to self dot marks. "
          "So a student can never be built with bad marks either.",
        term="Try to build a student with one hundred and five, and the setter refuses at once.",
        bug="A read only property is sometimes exactly what you want. An id number or a creation date should never change. "
            "Leave out the setter, and Python protects the value.",
        hint="Hint: in the setter, raise value error when the value is below zero.",
    ),
    71: dict(
        concept="You have used dunder methods all along. Numbers have dunder add, and lists have dunder len. "
                "Now your own classes join the same system.",
        A="Notice that dunder add returns a new vector and changes nothing. "
          "That matches how plus works on numbers. Two plus three never changes the two.",
        mid="Treat your objects like numbers. Operators should make new objects, not change the old ones.",
        B="Sorted and max need only less than to compare boxes. "
          "With one small method, every sorting tool in Python works with your class.",
        term="Add a box of size one, and it becomes the first box after sorting.",
        bug="The rule is, objects that are equal must have the same hash. "
            "A simple hash method returns the hash of a tuple of the same values that eq compares.",
        hint="Hint: dunder add returns Money of self dot amount plus other dot amount.",
    ),
    72: dict(
        concept="Plan the classes on paper first. Write each class name, its data, and its actions. "
                "If a class has too many jobs, split it into two classes.",
        A="Notice that borrow returns the book or None. The caller can check the result and print a clear message. "
          "This return value pattern is common in real libraries of code.",
        mid="Each object guards its own data. The library manages the list, and each book manages its own flag.",
        B="This second design puts loans on the member. Both designs work. "
          "Choose the one that answers the questions your program asks most often.",
        term="Return the book and let Ravi borrow it, and his loan list gets the title.",
        bug="This is the same bug we met with function defaults. The default list is made once, when Python reads the def. "
            "None as the default, and a new list inside, gives each object its own list.",
        hint="Hint: loop over the books, find the matching title, and set borrowed back to False.",
    ),
}
