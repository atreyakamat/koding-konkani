"""Longer narration for module 3 (EP 23-32). Each text is added to the end of the matching text in m03.py.

Keys: intro, concept, A, mid, B, term, bug, hint. gen.py apply_ext explains where each one goes.
Rules: docs/python-bible/STE.md. The Shorts keep their own scripts.
"""
EXT = {
    23: dict(
        concept="You do not need to learn every method today. Learn these five well. "
                "When you need another one, type help of str in the Python shell, and read the list.",
        A="Methods can also chain. Text dot strip dot upper first removes the spaces, then makes capitals. "
          "Python runs the chain from left to right, and each step gets a new string.",
        mid="So a method on a string never changes the string. It always gives you a new object, here a list.",
        B="Split without anything in the brackets cuts at any run of spaces. "
          "You can also give it a separator. Split with a comma cuts a line of comma separated values.",
        term="Change the dash in the join to a space, and the words join with spaces again.",
        bug="Remember the tailor. You cannot change the old shirt, but you can ask for a new one. "
            "Tie the name to the new string, and the old one disappears.",
        hint="Hint: chain strip and upper on one line, inside a print.",
    ),
    24: dict(
        concept="Slices are safe. If the stop is past the end, Python stops at the end, without an error. "
                "Only a single index can be out of range.",
        A="Notice how the last two slices fit together. Up to three, and from three onwards, make the whole word again. "
          "The same number is the stop of one slice and the start of the other.",
        mid="Slices work the same way on lists, which you meet next. Learn them once, and use them everywhere.",
        B="The reverse slice is a famous Python trick. You can use it to check a palindrome, a word that reads the same both ways. "
          "Compare the word with its reverse.",
        term="Try the slice with a step of three. You get every third letter.",
        bug="The rule to remember is, the last index is one less than the length. "
            "Draw the boxes and number them from zero when you are unsure.",
        hint="Hint: use a slice up to three for the start, and a slice from minus three for the end.",
    ),
    25: dict(
        concept="A list can hold any values, even a mix of numbers and text. "
                "Most good lists hold one type of value, like marks or names. That makes loops simpler.",
        A="Notice that append takes exactly one item. To add several items, call append several times, or use the extend method. "
          "Extend adds every item from a second list.",
        mid="Keep this picture in mind for the next few episodes. One list, one name, and the list itself changes.",
        B="Sum and len are the standard pair for an average. Sum adds the items. Len counts them. "
          "Divide the first by the second. This pattern appears in many programs.",
        term="Change another mark, run it again, and check the new average by hand.",
        bug="A method that changes a list usually returns None. Append, sort and remove all work like this. "
            "So call them on a line of their own.",
        hint="Hint: make the list, call append once, then print the list and its len.",
    ),
    26: dict(
        concept="Pop can also take a position. Pop of zero takes the first item out. "
                "Remove works by value, and pop works by position. Choose the one that fits your data.",
        A="Notice line four. Pop is the only method here that gives back a value. "
          "So pop is the right tool when you need the item you take out.",
        mid="Every item in a list is an object of its own. The list only holds the links to them.",
        B="The word in also works on strings. Crab in the word crabcrab is True. "
          "It is one of the most useful questions in Python, so use it often.",
        term="Add another fish to the list, and the count becomes three.",
        bug="Errors like this protect your data. A silent skip could hide a real mistake. "
            "So the habit is, check with in, then act.",
        hint="Hint: call insert, then pop, then print the list once at the end.",
    ),
    27: dict(
        concept="These helpers keep your loops short and safe. You never count by hand, so you never count wrong. "
                "Python programmers rarely write range of len of a list. They use enumerate.",
        A="Notice the two names after for, joined by a comma. Enumerate gives a pair, and Python unpacks it into i and beach. "
          "This is the same unpacking that we used to swap two names.",
        mid="Loops read the list one item at a time. They never copy it unless you ask.",
        B="Zip can join three or more lists too. Each round gives one item from each list. "
          "Keep the lists in the same order, or the pairs do not match.",
        term="Add a third name and a third mark, and the loop prints three lines.",
        bug="A copy is easy to make. A slice with nothing on either side of the colon copies the whole list. "
            "Loop over the copy, and remove items from the original.",
        hint="Hint: use enumerate with start equals one, and print the number and the food.",
    ),
    28: dict(
        concept="This idea matters for every object that can change, like lists and dictionaries. "
                "Numbers and strings cannot change, so sharing them is always safe.",
        A="Notice that we never touched the name a after line two. Still, a shows the four. "
          "That proves there is only one list, with two names on it.",
        mid="Two names on one object is called an alias. Aliases are useful, but only when you plan them.",
        B="Double equals and is ask different questions. Double equals asks, do they hold the same values? "
          "Is asks, are they the very same object? Here a and c are equal, but they are not the same object.",
        term="Print a double equals c, and you get True. Then print a is c, and you get False.",
        bug="Ask yourself one question before you change a list. Which names point at this list? "
            "If more than one name does, every name sees the change.",
        hint="Hint: use the copy method, then append to the copy only.",
    ),
    29: dict(
        concept="Use a tuple for values that belong together and do not change. A map position, a date, or a colour are good examples. "
                "A tuple also uses less memory than a list.",
        A="The brackets are optional when you make a tuple. The comma makes the tuple. "
          "Spot equals fifteen, comma, seventy three gives the same tuple.",
        mid="Because a tuple can never change, many names can share it safely, just like a string.",
        B="The number of names on the left must match the number of items, unless one name has a star. "
          "With the star, Python fills the other names first, and the star name gets the rest.",
        term="Move the star to the last name, and see which name gets the list now.",
        bug="This error is a feature. A tuple promises that its values stay fixed. "
            "So you can pass it to any function, and know that nobody changes it.",
        hint="Hint: write r, g and b on the left of the equals sign.",
    ),
    30: dict(
        concept="Sorting works on numbers and on text. Python compares text letter by letter, so capital letters come before small letters. "
                "Keep your words in one case before you sort them.",
        A="Remember which tool changes what. Sort changes the list it is called on. "
          "Sorted takes any collection and returns a new list.",
        mid="If you need the original order later, use sorted and keep both lists. If not, sort in place and save memory.",
        B="A key can be any function that takes one item. Key equals str dot lower sorts words without caring about capital letters. "
          "The words themselves do not change.",
        term="Add the word kiwi to the list. It has four letters, so it lands between fig and apple.",
        bug="Append, sort, insert and remove all return None. Pop is the exception, because it gives back the item. "
            "Learn this short list, and the bug never surprises you again.",
        hint="Hint: use sorted with reverse equals True.",
    ),
    31: dict(
        concept="Read the brackets from left to right. Board of one gives a row. Board of one, then of two gives one cell in that row. "
                "Rows first, columns second, every time.",
        A="Notice that the rows can have different lengths. Python does not force a square. "
          "Most grids keep every row the same length, so the loops stay simple.",
        mid="Each row has its own arrow, so changing a cell in one row leaves the other rows alone. Unless two arrows point at the same row.",
        B="Count the rounds again. Two rows times three cells is six additions. "
          "The same pattern works for any size of grid, because the loops read the lengths for you.",
        term="Change the six to sixty, and the total becomes seventy five.",
        bug="The star on a list copies the arrows, not the rows. So three arrows point at one row. "
            "Draw the picture whenever a grid change appears in more than one place.",
        hint="Hint: in a loop of three rounds, append a new list of three zeros each time.",
    ),
    32: dict(
        concept="Plan the data before the code. Here the data is one list of whole numbers. "
                "Each step of the program either adds to that list or reads from it.",
        A="Notice line three. It does three jobs in one line. Input reads the text. Int turns it into a number. Append stores it. "
          "Read it from the inside out, as we practised with conversion.",
        mid="Starting with an empty list is a common pattern. It is the accumulator pattern, but for lists instead of totals.",
        B="Max and min save you from writing a loop. They read the whole list and return one item. "
          "They work on text too, and then they use alphabetical order.",
        term="Change the marks, and predict the count before you run it.",
        bug="Always ask, what if the list is empty? Empty input is common. "
            "A user can press Enter without typing, or a file can have no lines.",
        hint="Hint: add a second counter for marks below forty, and print it at the end.",
    ),
}
