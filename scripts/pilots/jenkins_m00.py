"""Jenkins course, pilot episode: EP 01 Hello, Jenkins! (module 0, Meet Jenkins).

Every Jenkinsfile runs with the real pipeline engine in jenkinsfile-runner (Docker). The job name in the
console is set to hello-goa, the name the episode uses for the job on a real Jenkins server.
"""
import runners

COURSE = dict(
    key="jenkins", name="Jenkins", bible="jenkins-bible", series="Jenkins for Beginners", fence="groovy", hashtag="jenkins",
    intro_line="Every Jenkinsfile ran with the real Jenkins pipeline engine (jenkinsfile-runner); re-check the console on the current Jenkins LTS.",
    base_tags=["jenkins", "jenkins for beginners", "jenkins pipeline", "ci cd", "koding konkani",
               "devops for beginners", "first year engineering", "coding in goa", "learn jenkins"],
)
MODULE = {"id": 0, "name": "Meet Jenkins", "range": "1–4", "colours": "Butter + Tomato", "bg": "butter"}
EPISODES = []

HELLO = '''
pipeline {
    agent any
    stages {
        stage('Hello') {
            steps {
                echo 'Namaskar, Goa!'
            }
        }
    }
}
'''


def run(mode="run"):
    return lambda s: {**runners.jenkins_run(s, "hello-goa", mode), "tool": runners.jenkins_version()}


EPISODES.append(dict(
    n=1, title="Hello, Jenkins!", spoken="your first pipeline", yt="Your First Jenkins Pipeline: Hello, Jenkins",
    thumb="HELLO, JENKINS!", vis="a butler in a bow tie who carries a tray of green ticks",
    goals=["say what CI and a pipeline are", "write a Jenkinsfile with one stage", "read the console output of a build"],
    tags=["hello world jenkins", "first jenkinsfile", "what is jenkins", "declarative pipeline", "ci cd for beginners"],
    analogy="the poder, the Goan bread man, who comes every morning without a reminder",
    c_pts=["CI means you test every change at once", "A Jenkinsfile describes the pipeline", "Jenkins runs the stages in order"],
    hook="Your code gets tested every time you push it.",
    intro="Every time you push your code, Jenkins can build it and test it for you. "
          "Today you write your first pipeline. I speak slowly on purpose. If that feels slow, set the video speed to one point five.",
    concept="A team writes code all day. Each person changes a few files and pushes the changes. "
            "Somebody must build and test every change. If nobody tests it, a mistake hides for weeks.\n"
            "Continuous integration, or C I, fixes this. A server builds and tests your code after every push. "
            "Jenkins is a free C I server. Many companies have used it for more than fifteen years.\n"
            "Think of the poder, the Goan bread man. Every morning he comes to your door with fresh bread. "
            "You do not call him. He comes every day, on his own.\n"
            "Jenkins does the same for your code. You describe the steps in a file called Jenkinsfile. "
            "The steps together are a pipeline.",
    A=dict(id="hello", file="Jenkinsfile", label="Your first pipeline", on="a pipeline with one stage that prints Namaskar, Goa!",
           src=HELLO, run=run(),
           narr="[HL: pipeline {] Every Jenkinsfile of this kind starts with the word pipeline. "
                "Curly braces hold everything that belongs to the pipeline. "
                "[HL: agent any] The agent is the computer that does the work. Any means Jenkins can pick any free computer. "
                "[HL: stages {] Stages hold the big parts of the job, such as build and test. "
                "[HL: stage('Hello')] Our only stage has the name Hello. Each stage name shows on the Jenkins screen. "
                "[HL: steps {] Steps are the small actions inside a stage. "
                "[HL: echo] The echo step prints the words Namaskar, Goa in the console. "
                "[HL: pipeline {] Count the braces. Each opening brace needs a closing brace."),
    ill=dict(label="From push to report",
             on="five steps: push, Jenkins sees the change, build, test, report",
             data={"kind": "flow", "steps": [
                 {"id": "s1", "label": "Push", "detail": "You push a change to GitHub"},
                 {"id": "s2", "label": "Notice", "detail": "Jenkins sees the new change"},
                 {"id": "s3", "label": "Build", "detail": "Jenkins runs the Build stage"},
                 {"id": "s4", "label": "Test", "detail": "Jenkins runs the Test stage"},
                 {"id": "s5", "label": "Report", "detail": "A green tick or a red cross for the whole team"}]},
             narr="Here is the full journey. First, you push a change to GitHub. "
                  "Second, Jenkins sees the new change. "
                  "Third, Jenkins runs the build stage. Fourth, it runs the test stage. "
                  "Last, it shows a report. A green tick means every stage passed. A red cross means a stage failed. "
                  "The whole team sees the report, so a mistake cannot hide for long."),
    B=dict(id="buildtest", file="Jenkinsfile", label="Two stages", on="a Build stage and a Test stage that run shell commands",
           src='''
pipeline {
    agent any
    stages {
        stage('Build') {
            steps {
                sh 'echo Building the app'
            }
        }
        stage('Test') {
            steps {
                sh 'echo Testing the app'
            }
        }
    }
}
''', run=run(),
           narr="[HL: stage('Build')] Now the pipeline has two stages. The first one has the name Build. "
                "[HL: sh 'echo Building] The sh step runs a shell command on the agent. "
                "Today the command only prints a line. In later episodes it compiles real code. "
                "[HL: stage('Test')] The second stage has the name Test. "
                "[HL: sh 'echo Testing] It runs one more shell command. "
                "[HL: stage('Build')] Jenkins runs the stages in order, from top to bottom. "
                "If the build stage fails, Jenkins skips the test stage."),
    term_on="Jenkins console: Build Now, then Console Output",
    term_narr="Open the job in Jenkins and press Build Now. Then open the console output. "
              "First, Jenkins fetches your code. That is the checkout stage. "
              "Then Jenkins prints each stage and each command. "
              "The lines with a plus sign show the shell commands. "
              "At the end, the console says Finished, Success.",
    term_short="Press Build Now, and open the console output. Jenkins prints each stage and each command. "
               "At the end, it says Finished, Success.",
    s3_title="Two stages in one pipeline",
    recap=["C I builds and tests every change.", "A Jenkinsfile describes the pipeline.",
           "Stages hold steps, and steps do the work.", "Jenkins runs the stages in order, from top to bottom."],
    bug=dict(title="A missing letter in steps", file="Jenkinsfile", kind="pipeline", tool_name="Jenkins",
             wrong_note="the stage says step, not steps",
             wrong=HELLO.replace("steps {", "step {"),
             fixed_note="the block is called steps again", fixed=HELLO,
             run_wrong=run("error"), run_fixed=run(),
             why="A stage must hold a block called steps, with an s. Jenkins checks the whole Jenkinsfile before it runs any stage.",
             narr="Bug of the Day. Look inside the Hello stage. The block says step, without the letter s. "
                  "Jenkins stops before it runs anything. "
                  "The console names the line, and it says that step is not a known section of a stage. "
                  "A stage must hold a block called steps, with an s. "
                  "Add the letter s, and the pipeline runs. "
                  "Here is a tip. Jenkins checks the whole file first. So a typo in the last stage stops the first stage too."),
    pun="Jenkins and I have a deal. I push the code, and it pushes back the errors.",
    task="add a Deploy stage", challenge="Add a third stage called Deploy that prints the words Deploying to Goa.",
    answer="Copy the Test stage, and paste it under the Test stage. "
           "Change the name to Deploy, and change the words to Deploying to Goa. Check that every brace still has a partner.",
    next_line="Next: EP 02 · Installing Jenkins with Docker", next_say="Like the poder every morning, Jenkins comes back after every push. Next time, we install Jenkins on your computer with Docker.",
    moves={
        1: 'hook spoken in the first 3 s; speed tip chip shows for 3 s in the first 10 s',
        2: 'slow push; parallax on the poder and his bicycle',
        3: 'focus pull on each block; matching braces flash together',
        4: 'signature shot: a push rings the bicycle bell; the stage lights turn green one after another, then a big green tick',
        5: 'the Test stage turns tomato as the change from file 1',
        6: 'window pop; only the stage names, the plus lines and Finished: SUCCESS stay bright; the Pipeline lines dim to 35 percent',
        7: 'punch-in on each number as it is spoken',
        8: 'music stops; 1.0 s silence, then the buzzer; impact frame on step; error holds about 10 s',
        9: 'a breath after the turn',
        10: 'parallax background shapes',
        11: 'echo: the bell rings and three green lights show before the next-episode card',
    },
))
