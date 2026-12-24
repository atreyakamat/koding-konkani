"""Longer narration for module 6 (EP 51-60). Each text is added to the end of the matching text in m06.py.

Keys: intro, concept, A, mid, B, term, bug, hint. gen.py apply_ext explains where each one goes.
Rules: docs/python-bible/STE.md. The Shorts keep their own scripts.
"""
EXT = {
    51: dict(
        concept="Files hold text that outlives your program. Notes, settings, scores and logs all live in files. "
                "Reading a file is the first step to working with real data.",
        A="Notice that read gives one long string, new lines included. That is fine for a short file. "
          "For a large file, read it line by line, as the next program does.",
        mid="Close the file as soon as you have the data. An open file holds a resource that the system needs back.",
        B="A loop over a file reads only one line at a time. So it works even for a file that is bigger than your memory. "
          "Readlines loads every line at once, which is fine for small files.",
        term="Add a fourth beach to notes dot txt, and the count becomes four.",
        bug="Run the program from the folder that holds the file. "
            "If you run it from another folder, Python looks for the file there, and cannot find it.",
        hint="Hint: use readlines, then print the len of the list.",
    ),
    52: dict(
        concept="Write expects a string. To save a number, turn it into text first with str or an f-string. "
                "Python never converts it for you here.",
        A="Notice the backslash n at the end of each write. Without it, Day one and Day two sit on the same line. "
          "Print adds a new line for you, but write does not.",
        mid="When you are unsure, use append. A file in append mode never loses data. Write mode is only right when you want a fresh file.",
        B="Count works on any string. Here it counts the word Day in the whole file text. "
          "That is a quick way to check that the append worked.",
        term="Run the append program again, and the count becomes four.",
        bug="Before you open a file in write mode, ask one question. Do I want to keep what is there? "
            "If the answer is yes, use append.",
        hint="Hint: open the file with the letter a, and end the line with backslash n.",
    ),
    53: dict(
        concept="The with statement works with many tools, not only files. Network connections and locks use it too. "
                "Any tool that needs a clean finish can use with.",
        A="Notice that the print lines are outside the block. The file is already closed there. "
          "Keep the block short. Read the data inside, and use it outside.",
        mid="From now on, every program in this course opens files with with. It is the safe default.",
        B="Each with block opens and closes its own file. "
          "The second block reads exactly what the first block saved, because the first block closed the file first.",
        term="Change Hello to your own name in the first block, and run it again.",
        bug="Buffers make writing fast. Python collects small writes and sends them to the disk together. "
            "Closing the file sends the last part, so never skip the close.",
        hint="Hint: inside the with block, read one line with readline, then strip it.",
    ),
    54: dict(
        concept="Keep the try block small. Put only the risky line inside it. "
                "Then you know exactly which line the except is protecting.",
        A="Notice that the error type matches the message you met in earlier episodes. "
          "Value error was the name of the crash when int read the word abc. Now we catch it.",
        mid="Use try when a problem can happen even in good code, like bad user input or a missing file.",
        B="Finally is the place for clean up work. Closing a file or saying goodbye belong there, "
          "because finally runs whether the try worked or failed.",
        term="Add the text twenty to the list, and the program prints zero, ok, done twenty.",
        bug="A wrong message is worse than a crash. The crash at least shows the real problem. "
            "Catch only what you can handle, and let every other error stop the program.",
        hint="Hint: put the int line in try, and catch value error.",
    ),
    55: dict(
        concept="Raise an error when a function gets a value that makes no sense. "
                "It is better to stop early with a clear message than to carry on with bad data.",
        A="Notice that the message travels with the error. When we print e, we see the text we wrote in the raise line. "
          "Write messages that tell the user what to fix.",
        mid="Handle the error at the level that knows what to do. Often that is the part of the program that talks to the user.",
        B="A custom error type makes your except blocks precise. "
          "Except bill error catches only payment problems, and leaves every other error alone.",
        term="Call pay with fifty instead, and no error appears.",
        bug="Order except blocks like a sieve, from fine to coarse. "
            "The narrow error types come first, and the wide Exception comes last.",
        hint="Hint: compare the score with one hundred, and raise value error with a short message.",
    ),
    56: dict(
        concept="Put your imports at the top of the file. A reader then sees at once which tools the program needs. "
                "Python runs a module only once, even if two files import it.",
        A="Notice the two styles. Shacktools dot label tells the reader where label comes from. "
          "The plain label is shorter, but the reader must look at the import line to find its home.",
        mid="To see what a module offers, import it in the Python shell and type dir of the module name.",
        B="Floor always goes down to a whole number, and ceil always goes up. "
          "Round goes to the nearest one. Three tools, three different rules.",
        term="Change two point seven to minus two point seven, and floor gives minus three.",
        bug="If the spelling is right and the error stays, the module may be a package that you must install first. "
            "The next episode shows how.",
        hint="Hint: multiply math dot pi by three times three, then round to two places.",
    ),
    57: dict(
        concept="Dunder means double underscore. Python uses dunder names for its own special values. "
                "You meet many more of them when we study classes.",
        A="Notice that importing a file runs it from top to bottom. Every def and every top level line runs. "
          "The guard is what keeps the test line quiet.",
        mid="Almost every Python file you find online ends with this guard. Now you know why.",
        B="Put the code that you use for trying out the module under the guard. "
          "Then the same file is both a library for others and a small program you can run.",
        term="Remove the guard and import the file from another script. The six prints there too.",
        bug="Keep the top level of a module for definitions only. Functions, classes and constants are fine. "
            "Prints and input calls belong under the guard.",
        hint="Hint: put the print under if dunder name equals dunder main, at the bottom of the file.",
    ),
    58: dict(
        concept="Keep a file called requirements dot txt in each project. It lists the packages the project needs. "
                "Another person can then install all of them with one pip command.",
        A="This try and except trick is useful in your own programs too. "
          "A program can check for an optional package, and use a simpler path when the package is missing.",
        mid="Never commit the virtual environment folder to git. It is big, and anyone can rebuild it from the requirements file.",
        B="The sys module is part of the standard library, so it needs no install. "
          "It tells you many facts about the running Python, like its version and its search path.",
        term="Activate your environment, run the script again, and see True.",
        bug="Python dash m pip always installs into the Python you name. "
            "That one habit avoids most of these problems.",
        hint="Hint: run python dash m venv dot venv, then activate it, then list the packages.",
    ),
    59: dict(
        concept="Choose the format by the data. A table of rows fits CSV, and a spreadsheet can open it. "
                "Nested data, like a dictionary of lists, fits JSON.",
        A="Notice the with block around the loop. The reader needs the file to stay open while it reads. "
          "So the loop sits inside the with block, not after it.",
        mid="The csv module also handles commas inside quotes, which a plain split cannot do. So use the module for real files.",
        B="Dumps and loads have an s at the end, for string. They work with text in memory. "
          "Dump and load without the s work with an open file instead.",
        term="Add a third row to marks dot csv, and the reader prints three names.",
        bug="Test a round trip with small data before you trust it. "
            "Save, load, and compare with double equals. If the answer is False, look at the keys and the types.",
        hint="Hint: start a total at zero, and add int of each row's marks inside the loop.",
    ),
    60: dict(
        concept="Saving after every change is simple and safe. If the program crashes later, the last change is already on disk. "
                "Small apps rarely need anything more clever.",
        A="Notice the except line. File not found is normal on the first run, so we handle it quietly. "
          "Any other error still shows, because we only catch this one type.",
        mid="This pattern turns any dictionary into saved data. Scores, settings and to do lists all work the same way.",
        B="This second program only reads the file. It never writes. "
          "Keeping reading and writing in separate places makes the data harder to damage by mistake.",
        term="Run the first program, then run this one again, and Asha appears in the list.",
        bug="Catch both errors in one except by putting them in brackets with a comma between them. "
            "Then one fallback line handles a missing file and an empty file.",
        hint="Hint: check Ravi in contacts, delete the pair with del, then dump the dictionary again.",
    ),
}
