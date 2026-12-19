"""Java course, pilot episode: EP 01 Hello, Java! (module 0, Meet Java)."""
import runners

COURSE = dict(
    key="java", name="Java", bible="java-bible", series="Java Programming", fence="java", hashtag="java",
    intro_line="Every sample compiled with javac `-Xlint:all` (JDK 21) and run with java.",
    base_tags=["java", "java for beginners", "java tutorial", "koding konkani", "icse computer applications",
               "class 11 computer science", "first year engineering", "coding in goa", "learn java"],
)
MODULE = {"id": 0, "name": "Meet Java", "range": "1–4", "colours": "Peach + Tomato", "bg": "peach"}
EPISODES = []

HELLO = '''
public class Hello {
    public static void main(String[] args) {
        System.out.println("Namaskar, Goa!");
    }
}
'''

EPISODES.append(dict(
    n=1, title="Hello, Java!", spoken="your first program, hello Java", yt="Your First Java Program: Hello, World",
    thumb="HELLO, JAVA!", vis="a coffee cup with steam that spells Namaskar, Goa!",
    goals=["say what Java and the JVM are", "write a class with a main method", "print text with System.out.println"],
    tags=["hello world java", "first java program", "what is java", "jdk 21", "println"],
    analogy="a pen drive: you save a file once, and any computer can open it",
    c_pts=["Java is a programming language", "javac turns your code into bytecode", "The JVM runs bytecode on any computer"],
    hook="One Java class can say hello to Goa.",
    intro="One Java class can say hello to Goa. Today you write it, in only five lines. I speak slowly on purpose. If that feels slow, set the video speed to one point five.",
    concept="Java is a programming language. You write your instructions in a text file. The name of the file ends in dot java.\n"
            "A tool called the Java compiler reads your file. It changes your text into bytecode. "
            "Bytecode is not for people. It is for the Java Virtual Machine, the J V M.\n"
            "The J V M runs your bytecode. Every computer with a J V M can run the same bytecode. "
            "Windows, Linux and Mac all have one. So you compile one time, and the program runs everywhere.\n"
            "Think of a pen drive. You save a file one time, and any computer can open it. "
            "Banks, Android apps and big websites use Java. Many schools in Goa teach it too.",
    A=dict(id="hello", file="Hello.java", label="Your first program", on="a five-line class that prints Namaskar, Goa!",
           src=HELLO, run=lambda s: {**runners.java_run(s, "Hello.java"), "tool": runners.java_version()},
           narr="[HL: public class Hello] In Java, every program lives inside a class. This class has the name Hello. "
                "The word public means that other code can use it. "
                "[HL: static void main] This is the main method. The J V M starts here, every time. "
                "Copy this line exactly. You can learn each word later in the course. "
                "[HL: System.out.println] This line prints the words Namaskar, Goa. Text goes inside double quotes. "
                "The word println prints the text, and then it moves to a new line. "
                "[HL: println] Look at the semicolon at the end. It ends the statement, like a full stop ends a sentence. "
                "[HL: public class Hello] One more rule. The class name and the file name must match. "
                "This class is Hello, so the file must be Hello dot java. Capital letters count."),
    ill=dict(label="Write, compile, run",
             on="three steps: write Hello.java, compile it to Hello.class, run it on the JVM",
             data={"kind": "flow", "steps": [
                 {"id": "s1", "label": "Write", "detail": "Type the code in Hello.java"},
                 {"id": "s2", "label": "Compile", "detail": "javac makes bytecode in Hello.class"},
                 {"id": "s3", "label": "Run", "detail": "java Hello starts the JVM. It shows Namaskar, Goa!"}]},
             narr="Here is the full journey. First, you write the code in Hello dot java. "
                  "Second, the Java compiler reads the file. It writes the bytecode in a new file, Hello dot class. "
                  "Third, you start the J V M with the command java and the class name. "
                  "The J V M runs the bytecode, and the words appear on the screen. "
                  "You repeat these three steps in every episode. Most mistakes appear in the compile step. "
                  "The compiler checks every line before it makes the bytecode."),
    B=dict(id="twolines", file="TwoLines.java", label="Two lines", on="two println lines run from top to bottom",
           src='''
public class TwoLines {
    public static void main(String[] args) {
        System.out.println("I am learning Java.");
        System.out.println("Keep coding, says Xecxec!");
    }
}
''', run=lambda s: {**runners.java_run(s, "TwoLines.java"), "tool": runners.java_version()},
           narr="[HL: public class TwoLines] This class has the name Two Lines, with no space. "
                "[HL: I am learning] The first println prints a line about you. "
                "[HL: Keep coding] The second println prints our sign-off. "
                "The J V M runs the lines in order, from top to bottom. "
                "[HL: I am learning] Each println is one statement, and each statement ends with a semicolon. "
                "If you swap the two lines, the sign-off prints first. Try it yourself after the video."),
    term_on="Terminal: javac TwoLines.java then java TwoLines",
    term_narr="Save the file as Two Lines dot java. Compile it with the Java compiler. "
              "Then run it with the command java and the class name. Do not add dot class at the end. "
              "The two lines appear, one under the other.",
    term_short="Compile it with the Java compiler. Then run it with the command java and the class name. "
               "The two lines appear, one under the other.",
    recap=["Java compiles your code to bytecode.", "The J V M runs the bytecode on any computer.",
           "Every program starts in a method called main.", "The file name must match the public class name."],
    bug=dict(title="A class name that does not match", file="Hello.java", kind="compile", tool_name="javac",
             wrong_note="the class name starts with a small h, but the file is Hello.java",
             wrong=HELLO.replace("public class Hello", "public class hello"),
             fixed_note="the class name matches the file name again", fixed=HELLO,
             run_wrong=lambda s: {**runners.java_run(s, "Hello.java", mode="compile"), "tool": runners.java_version()},
             run_fixed=lambda s: {**runners.java_run(s, "Hello.java"), "tool": runners.java_version()},
             why="A public class must live in a file with the same name. Java checks every letter, and capital letters count.",
             narr="Bug of the Day. Here the class name starts with a small h. The file name starts with a capital H. "
                  "The compiler stops and shows an error. It says that class hello is public. "
                  "It must live in a file with the name hello dot java. "
                  "Java checks every letter, and capital letters count. Change the small h to a capital H, and the program compiles. "
                  "Here is a tip for reading errors. The first part names the file and the line number. "
                  "After the word error, the compiler tells you the problem in plain words. Read that part slowly."),
    pun="Why do Java programmers wear glasses? Because they do not C sharp.",
    task="print your name and your village", challenge="Write a program that prints your name on one line and your village on the next line.",
    answer="Use two println lines inside main. For example, print Asha on the first line and Mapusa on the second. "
           "Keep the class name and the file name the same.",
    next_line="Next: EP 02 · Setting up the JDK", next_say="Today your computer said Namaskar, Goa. Next time, we set up the Java Development Kit on your own computer.",
    moves={
        1: 'hook spoken in the first 3 s; speed tip chip shows for 3 s in the first 10 s',
        2: 'slow push 1.00 to 1.04 over the scene',
        3: 'focus pull on each highlighted line; 0.7 s silence, then Namaskar, Goa! prints alone with one ding',
        4: 'signature shot: Hello.java folds into Hello.class, which drops into three laptops (Windows, Linux, Mac)',
        5: 'the new println lines turn tomato as the change from file 1',
        6: 'window pop from the code panel; commands type at reading speed',
        7: 'punch-in on each number as it is spoken',
        8: 'music stops; 1.0 s silence, then the buzzer; impact frame on the small h; error holds about 9 s',
        9: 'a breath after the turn',
        10: 'parallax background shapes',
        11: 'echo: Namaskar, Goa! types once more before the next-episode card',
    },
))
