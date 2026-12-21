"""Longer narration for module 4 (EP 33-40). Each text is added to the end of the matching text in m04.py.

Keys: intro, concept, A, mid, B, term, bug, hint. gen.py apply_ext explains where each one goes.
Rules: docs/python-bible/STE.md. The Shorts keep their own scripts.
"""
EXT = {
    33: dict(
        concept="Keys are usually strings or numbers. Values can be anything at all, even a list. "
                "Since Python three point seven, a dictionary keeps the pairs in the order you added them.",
        A="Notice that we used square brackets to read and to write. The same syntax does both jobs. "
          "If the key exists, Python reads or replaces. If it does not, a write adds it and a read fails.",
        mid="A dictionary finds a key in one step, even with a million pairs. A list has to walk item by item.",
        B="Del is a statement, not a method, so it has no dot. It works on lists too. "
          "Del of a list at index zero removes the first item.",
        term="Add the prawns line back, and the in test gives True again.",
        bug="A key error always names the missing key. Check its spelling first. "
            "Keys are case sensitive, so Crab and crab are two different keys.",
        hint="Hint: use the drink name as the key and the price as the value.",
    ),
    34: dict(
        concept="Use get when a missing key is normal, like an optional setting. "
                "Use square brackets when the key must exist, so a missing key shows up as an error at once.",
        A="Notice the default value in line three. You choose it. Zero makes sense for a price or a count. "
          "An empty string makes sense for a name.",
        mid="A view is a window, not a copy. Look through it, and you always see the dictionary as it is now.",
        B="A loop over values is the fastest way to total a dictionary. "
          "There is also a shortcut. Sum of prices dot values gives the same total in one line.",
        term="Add a fourth fish with a price, and check the new total by hand.",
        bug="The safe pattern is short. Loop over list of the dictionary. "
            "List makes a fixed copy of the keys, and the loop walks that copy.",
        hint="Hint: start a total at zero, then add each value in a loop over marks dot values.",
    ),
    35: dict(
        concept="Sets are the fastest way to remove duplicates. Turn a list into a set, and every repeat disappears. "
                "Turn it back into a list if you need an order.",
        A="Notice that a set prints in its own order, not in the order you typed. "
          "That is why we sort it before we print. Never rely on the order of a set.",
        mid="Only values that cannot change can go in a set. Numbers, strings and tuples work. Lists do not.",
        B="Picture two circles that overlap, like a Venn diagram. Union is both circles. "
          "Intersection is the overlap. Difference is the first circle without the overlap.",
        term="Swap a and b in the last line. The difference is now just four.",
        bug="Remember the rule like this. Curly brackets with pairs make a dictionary. "
            "Curly brackets with single values make a set. Empty curly brackets make a dictionary.",
        hint="Hint: pass the list to the set function, then print the len.",
    ),
    36: dict(
        concept="Draw the shape of nested data before you read it. Write the outer type, then what is inside it. "
                "A list of dictionaries is the most common shape you meet.",
        A="Read line three from left to right. First the key mains, which gives a list. Then index one, which gives a string. "
          "Each bracket opens one more level.",
        mid="Because the inner lists are objects, you can change one dish without touching the dictionary.",
        B="A list of dictionaries works like a small table. Each dictionary is a row, and each key is a column. "
          "Many web services send data in exactly this shape.",
        term="Add a third student to the list, and the loop prints three lines.",
        bug="Deep data needs careful reading. Check each level before you go one step deeper. "
            "Or print the whole structure first, and look at its shape.",
        hint="Hint: use the key asha, then the key science.",
    ),
    37: dict(
        concept="Read a comprehension out loud. Squares is n times n, for each n in nums. "
                "If it sounds like a clear sentence, the line is good.",
        A="Compare the comprehension with the loop it replaces. The loop needs an empty list, a for line and an append. "
          "The comprehension does all three jobs in one line.",
        mid="Each comprehension makes one new list. Here we made two, so we have three lists in memory.",
        B="You can also loop over a string inside a comprehension. Then each item is one character. "
          "For example, a comprehension can collect only the vowels of a word.",
        term="Add a fourth word to the list, and both lists get one more item.",
        bug="Two kinds of if exist here. A filter if goes at the end, and it drops items. "
            "An if with else goes at the front, and it changes items.",
        hint="Hint: put n times two at the front, then for n in the list.",
    ),
    38: dict(
        concept="Comprehensions for dictionaries and sets follow the same rules as list comprehensions. "
                "You can add an if at the end to keep only some items.",
        A="Notice the colon inside the curly brackets. It is the only thing that turns a set comprehension into a dictionary comprehension. "
          "The left of the colon makes the key, and the right makes the value.",
        mid="Plan your keys first. A good key is unique for every item, like a name or an id number.",
        B="The expression w at index zero takes the first letter of each word. "
          "Any expression works here, so a set comprehension can collect lengths, letters or whole words.",
        term="Add the word apple, and the set grows to three letters.",
        bug="Silent data loss is worse than an error, because nothing warns you. "
            "Compare the length of the result with the length of the source when you test.",
        hint="Hint: use curly brackets, with n colon n times n, for n in range one to six.",
    ),
    39: dict(
        concept="Counting appears everywhere. Votes in an election, words in a book, and visitors per beach all use this pattern. "
                "Learn it once, and you can count anything.",
        A="Trace the loop by hand. B is new, so it starts at one. A is new, so it starts at one. N is new too. "
          "Then a and n come back, and their counts go up.",
        mid="The dictionary grows one key for each new letter, and never more. So its size is the number of different letters.",
        B="Most common with no number gives every item, from the highest count to the lowest. "
          "With a number, it gives only that many items from the top.",
        term="Change the text to coconut, and o and c both reach two.",
        bug="Get with a default is the safest way to read a tally. "
            "It never fails, so the first sighting and every later one use the same line.",
        hint="Hint: use the get pattern inside a loop over the word.",
    ),
    40: dict(
        concept="Write the steps as a short list before you code. Read, clean, split, count, report. "
                "Each step is one or two lines in the program.",
        A="Notice that line two cleans the text before anything else happens. "
          "Clean data at the start, and the rest of the program becomes simpler.",
        mid="Choose the shape that answers your question. A list keeps the order. A dictionary keeps the counts.",
        B="This short program is a quick check for the bigger one. If the unique count is four, the dictionary must have four keys. "
          "Two tools giving the same answer builds your confidence.",
        term="Add the word sea once more, and the total grows to seven, but the unique count stays at four.",
        bug="Punctuation causes a similar problem. Sun with a full stop and sun without one count as two words. "
            "A later episode shows how to remove punctuation.",
        hint="Hint: use len of set of words for the unique count.",
    ),
}
