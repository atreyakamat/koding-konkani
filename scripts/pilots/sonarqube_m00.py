"""SonarQube course, pilot episode: EP 01 Hello, SonarQube! (module 0, Meet SonarQube).

The compose file is checked with `docker compose config`. The status JSON and every scan come from a real
SonarQube Community Build server (Docker, built-in H2 database, for checks only) and the real SonarScanner
CLI container. The token for the scan is made on the fly and passed only in the environment, never in a file.
"""
import runners

COURSE = dict(
    key="sonarqube", name="SonarQube", bible="sonarqube-bible", series="SonarQube for Beginners", fence="yaml",
    hashtag="sonarqube",
    intro_line="Every scan ran with the real SonarScanner CLI against a real SonarQube Community Build server in Docker.",
    base_tags=["sonarqube", "sonarqube for beginners", "code quality", "static analysis", "koding konkani",
               "devops for beginners", "first year engineering", "coding in goa", "learn sonarqube"],
)
MODULE = {"id": 0, "name": "Meet SonarQube", "range": "1–4", "colours": "Lilac + Tomato", "bg": "lilac"}
EPISODES = []

HELLO_PY = 'print("Namaskar, Goa!")\n'

PROPS = '''
sonar.projectKey=hello-goa
sonar.projectName=Hello Goa
sonar.sources=.
'''


def status(src):
    runners.compose_config(src)
    return {**runners.sonar_status(), "tool": runners.sonar_version()}


def scan(mode="run"):
    return lambda s: {**runners.sonar_scan({"sonar-project.properties": s, "hello.py": HELLO_PY}, mode),
                      "tool": runners.sonar_version() + " + SonarScanner CLI container 12.5"}


EPISODES.append(dict(
    n=1, title="Hello, SonarQube!", spoken="your first scan", yt="Your First SonarQube Scan: Hello, SonarQube",
    thumb="HELLO, SONARQUBE!", vis="a magnifying glass over a page of code with one green tick",
    goals=["say what static analysis and a quality gate are", "start SonarQube with Docker Compose", "scan a small project with SonarScanner"],
    tags=["hello world sonarqube", "first sonarqube scan", "what is sonarqube", "sonar scanner", "quality gate"],
    analogy="a food safety inspector, who checks the kitchen before the customers get sick",
    c_pts=["SonarQube reads your code without running it", "A scanner sends the code to the server", "A quality gate says pass or fail"],
    hook="Find bugs in your code before your users do.",
    intro="Your code runs, but it can still hide bugs. "
          "Today SonarQube finds them for you, before your users do. I speak slowly on purpose. If that feels slow, set the video speed to one point five.",
    concept="Your code compiles, and it runs. But it can still hide bugs, security holes and messy parts. "
            "Some problems show up only after months, when real users find them.\n"
            "SonarQube reads your code without running it. This is static analysis. "
            "It looks for bugs, weak spots in security and code smells. A code smell is code that works, but is hard to read or change.\n"
            "Think of a food safety inspector. The inspector checks the kitchen before the customers get sick, not after. "
            "SonarQube checks your code before your users get hurt.\n"
            "At the end, SonarQube gives a quality gate. It says pass or fail for the whole project. "
            "Many teams run it on every change.",
    A=dict(id="compose", file="compose.yaml", label="Start the server", on="a compose file that starts SonarQube on port 9000",
           src='''
services:
  sonarqube:
    image: sonarqube:26.12.0.136340-community
    ports:
      - "9000:9000"
''', run=status,
           note="`docker compose config` checked the file; the status line came from the same image on a real server (built-in database, for learning only)",
           narr="[HL: services:] This file is for Docker Compose. Compose starts one or more containers from one file. "
                "[HL: sonarqube:] We have only one service, and it has the name sonarqube. "
                "[HL: image: sonarqube] The image is the free community build of SonarQube. "
                "The long tag picks one exact version, so your server matches this video. "
                "[HL: ports:] The ports line connects port nine thousand on your computer to port nine thousand in the container. "
                "[HL: - \"9000:9000\"] So the browser can open the server at localhost, port nine thousand. "
                "[HL: services:] Start it with docker compose up. The first start takes about a minute. "
                "Then open the status page in your browser. When it says UP, the server is ready."),
    ill=dict(label="From code to quality gate",
             on="five steps: your code, the scanner, the server, the dashboard, the quality gate",
             data={"kind": "flow", "steps": [
                 {"id": "s1", "label": "Code", "detail": "Your project folder"},
                 {"id": "s2", "label": "Scanner", "detail": "SonarScanner reads every file"},
                 {"id": "s3", "label": "Server", "detail": "SonarQube checks the code against its rules"},
                 {"id": "s4", "label": "Dashboard", "detail": "Bugs, weak spots and code smells in one place"},
                 {"id": "s5", "label": "Quality gate", "detail": "Pass or fail for the whole project"}]},
             narr="Here is the full journey. First, you have your code in a folder. "
                  "Second, a tool called SonarScanner reads every file in the folder. "
                  "Third, the scanner sends what it found to the SonarQube server. "
                  "The server checks the code against hundreds of rules. "
                  "Fourth, the results appear on a dashboard in your browser. "
                  "Last, the quality gate says pass or fail."),
    B=dict(id="scan", file="sonar-project.properties", fence="properties", label="Your first scan",
           on="three settings tell the scanner what to scan", src=PROPS, run=scan(), payload=HELLO_PY,
           note="the scanned folder held this file and hello.py, a one-line Python program; the server address and the token came from environment variables, not from the file",
           narr="[HL: sonar.projectKey] Every project needs a key. The key is a unique name with no spaces. "
                "[HL: sonar.projectName] The project name is the name that people see on the dashboard. Spaces are fine here. "
                "[HL: sonar.sources] Sources tells the scanner where the code is. The dot means this folder. "
                "[HL: sonar.projectKey] Our folder holds this file and one small Python program. "
                "[HL: sonar.sources] Never write your password or your token in this file. "
                "The token goes in an environment variable, so it never lands on GitHub."),
    term_on="Terminal: docker run sonarsource/sonar-scanner-cli, then open localhost:9000",
    term_narr="Run the scanner from its Docker image, inside the project folder. "
              "The server address and the token go in as environment variables. "
              "The scanner works for a few seconds. "
              "At the end, it says analysis successful and execution success. "
              "Open the link in the browser, and your project appears on the dashboard.",
    term_short="Run the scanner from its Docker image, inside the project folder. "
               "At the end, it says analysis successful. Open the link, and your project appears on the dashboard.",
    s3_title="Your first scan",
    recap=["SonarQube reads your code without running it.", "A code smell is code that is hard to read or change.",
           "The scanner sends your code to the server.", "The quality gate says pass or fail for the whole project."],
    bug=dict(title="A small k in the project key", file="sonar-project.properties", kind="scan", tool_name="SonarScanner",
             fence="properties", wrong_note="projectKey is typed with a small k",
             wrong=PROPS.replace("sonar.projectKey", "sonar.projectkey"),
             fixed_note="projectKey has a capital K again", fixed=PROPS, payload=HELLO_PY,
             run_wrong=scan("error"), run_fixed=scan(),
             why="Property names are case sensitive. The scanner looks for projectKey with a capital K, so it does not see projectkey.",
             narr="Bug of the Day. Look at the first line. The word key starts with a small k. "
                  "The scanner stops at once. It says that a mandatory property is missing, the project key. "
                  "But the line is right there! The problem is the small k. "
                  "Property names are case sensitive. To the scanner, a small k makes a different word. "
                  "Change it to a capital K, and the scan works. "
                  "Here is a tip. Copy property names from the documentation. Do not type them from memory."),
    pun="SonarQube found a smell in my code. I told it, that is not a smell, that is Goan fish curry.",
    task="change the project name", challenge="Change the project name to the name of your village, and scan again.",
    answer="Change the line with projectName, for example to Mapusa, and run the scanner again. "
           "Keep the project key the same, so SonarQube updates the same project.",
    next_line="Next: EP 02 · Bugs, vulnerabilities and smells", next_say="Today the inspector checked your first project. Next time, we look at bugs, weak spots and code smells on the dashboard.",
    moves={
        1: 'hook spoken in the first 3 s; speed tip chip shows for 3 s in the first 10 s',
        2: 'slow push; parallax on a magnifying glass',
        3: 'focus pull on each key; 0.7 s silence, then the status page shows UP',
        4: 'signature shot: the magnifying glass sweeps across the code and the gate stamps PASS on pass or fail',
        5: 'punch-in on the token warning',
        6: 'window pop; only the two success lines stay bright',
        7: 'punch-in on each number as it is spoken',
        8: 'music stops; 1.0 s silence, then the buzzer; impact frame on the small k; error holds about 6 s',
        9: 'a breath after the turn',
        10: 'parallax background shapes',
        11: 'echo: the PASS stamp lands again before the next-episode card',
    },
))
