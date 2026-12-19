"""Docker course, pilot episode: EP 01 Hello, Docker! (module 0, Meet Docker)."""
import runners

COURSE = dict(
    key="docker", name="Docker", bible="docker-bible", series="Docker for Beginners", fence="dockerfile", hashtag="docker",
    intro_line="Every Dockerfile built with docker build and run with docker run (Docker Engine, Linux containers).",
    base_tags=["docker", "docker for beginners", "docker tutorial", "koding konkani", "containers",
               "devops for beginners", "first year engineering", "coding in goa", "learn docker"],
)
MODULE = {"id": 0, "name": "Meet Docker", "range": "1–4", "colours": "Sky + Tomato", "bg": "sky"}
EPISODES = []

HELLO = '''
# A tiny image that says hello
FROM alpine:3.20
CMD ["echo", "Namaskar, Goa!"]
'''


def run(tag):
    return lambda s: {**runners.docker_build_run({"Dockerfile": s}, tag), "tool": runners.docker_version()}


EPISODES.append(dict(
    n=1, title="Hello, Docker!", spoken="your first Dockerfile", yt="Your First Docker Container: Hello, Docker",
    thumb="HELLO, DOCKER!", vis="a blue whale that carries a steel tiffin box marked Namaskar, Goa!",
    goals=["say what an image and a container are", "write a Dockerfile with FROM and CMD", "build an image and run a container"],
    tags=["hello world docker", "first dockerfile", "what is docker", "docker build", "docker run"],
    analogy="a steel tiffin box: the whole meal is packed inside, so it tastes the same in any office",
    c_pts=["A Dockerfile is a recipe", "docker build makes an image", "docker run starts a container from the image"],
    hook="Pack your program in a box that runs anywhere.",
    intro="Your program works on your laptop, but it fails on the laptop of a friend. "
          "Today you pack it in a box that runs the same everywhere. I speak slowly on purpose. If that feels slow, set the video speed to one point five.",
    concept="Your program works on your laptop. Then it fails on the laptop of a friend. "
            "Maybe a tool is missing, or the version is different. Docker fixes this problem.\n"
            "Docker packs your program together with everything that it needs. The package is an image. "
            "When you start an image, you get a container. A container is a running copy of the image.\n"
            "Think of a steel tiffin box. Your mother packs the whole meal inside it. "
            "You open the box in your office in Panjim, and the meal tastes the same as at home.\n"
            "You write the recipe for an image in a text file. The name of the file is Dockerfile. "
            "Big companies and small startups use Docker every day.",
    A=dict(id="hello", file="Dockerfile", label="Your first Dockerfile", on="a three-line Dockerfile that prints Namaskar, Goa!",
           src=HELLO, run=run("hello"),
           narr="[HL: # A tiny image] A line that starts with a hash sign is a comment. Docker ignores it. "
                "Comments help people read the file. "
                "[HL: FROM alpine] Every Dockerfile starts with FROM. It names the base image. "
                "Alpine is a tiny Linux system. Our image starts from it, so we do not build a system ourselves. "
                "[HL: alpine:3.20] The part after the colon is the tag. It picks one exact version of Alpine. "
                "Always write a tag, so your image stays the same next year. "
                "[HL: CMD] CMD sets the command that runs when the container starts. "
                "Here the command is echo, and echo prints the words Namaskar, Goa. "
                "[HL: CMD] Each word goes inside double quotes, with commas between the words. "
                "This form is safe, and Docker reads it exactly."),
    ill=dict(label="Write, build, run",
             on="three steps: write the Dockerfile, build an image, run a container",
             data={"kind": "flow", "steps": [
                 {"id": "s1", "label": "Write", "detail": "Type the recipe in a file named Dockerfile"},
                 {"id": "s2", "label": "Build", "detail": "docker build packs everything into an image"},
                 {"id": "s3", "label": "Run", "detail": "docker run starts a container. It shows Namaskar, Goa!"}]},
             narr="Here is the full journey. First, you write the recipe in the Dockerfile. "
                  "Second, Docker builds the image. It reads the recipe from top to bottom, one line at a time. "
                  "Third, Docker runs a container from the image. The container runs the command, and the words appear. "
                  "You can run the same image ten times. You get ten containers, and each one is the same. "
                  "You repeat these three steps in every episode. "
                  "Most mistakes appear in the build step, so read the build output carefully."),
    B=dict(id="message", file="Dockerfile", label="RUN and CMD", on="RUN works at build time, CMD works when the container starts",
           src='''
FROM alpine:3.20
RUN echo "Packed by Xecxec" > /message.txt
CMD ["cat", "/message.txt"]
''', run=run("message"),
           narr="[HL: FROM alpine] This recipe starts from Alpine again. "
                "[HL: RUN echo] RUN is new. RUN works one time, when Docker builds the image. "
                "Here it writes the words Packed by Xecxec into a small file. The file is now a part of the image. "
                "[HL: CMD] CMD works every time a container starts. Here it uses cat to show the file. "
                "[HL: RUN echo] Remember the difference. RUN prepares the box, and CMD opens it. "
                "Many beginners mix up these two words, so say it again. RUN at build time, CMD at start time."),
    term_on="Terminal: docker build -t message . then docker run --rm message",
    term_narr="Open a terminal in the folder of the Dockerfile. Build the image and give it the name message. "
              "The dot at the end means this folder. "
              "Then run a container from the image. The remove option deletes the container when it stops. "
              "The words Packed by Xecxec appear.",
    term_short="Build the image and give it the name message. Then run a container from the image. "
               "The words Packed by Xecxec appear.",
    recap=["An image is a package of your program and everything that it needs.",
           "A container is a running copy of an image.",
           "FROM picks the base image, and CMD sets the start command.",
           "RUN works at build time, and CMD works at start time."],
    bug=dict(title="A misspelled instruction", file="Dockerfile", kind="build", tool_name="docker build",
             wrong_note="the CMD instruction is typed as CDM",
             wrong=HELLO.replace("CMD [", "CDM ["),
             fixed_note="the instruction is CMD again", fixed=HELLO,
             run_wrong=lambda s: {**runners.docker_build_run({"Dockerfile": s}, "bug", mode="build"), "tool": runners.docker_version()},
             run_fixed=run("bugfixed"),
             why="Docker knows a fixed list of instructions, such as FROM, RUN and CMD. A word that is not on the list stops the build.",
             narr="Bug of the Day. Look at the last line. The letters of CMD are in the wrong order. "
                  "It says C D M. Docker stops the build at once, and it even asks, did you mean C M D. "
                  "The error names the file and the line number, and it says unknown instruction. "
                  "Docker knows a short list of instructions, and C D M is not on the list. "
                  "Change it back to C M D, and the build works. "
                  "Here is a tip. Write instructions in capital letters. Then a typo is easy to see."),
    pun="I asked Docker for a holiday in Goa. It sent me an image of the beach.",
    task="print your name and your village", challenge="Change the first Dockerfile so that it prints your name and your village.",
    answer="Change the words inside the CMD line, for example to Asha from Mapusa. "
           "Keep the double quotes and the commas. Then build and run the image again.",
    next_line="Next: EP 02 · Installing Docker Desktop", next_say="Today you packed a box that says Namaskar, Goa. Next time, we install Docker Desktop on your Windows computer.",
    moves={
        1: 'hook spoken in the first 3 s; speed tip chip shows for 3 s in the first 10 s',
        2: 'slow push; parallax on two laptops, one red cross and one green tick',
        3: 'focus pull on each highlighted line; 0.7 s silence, then Namaskar, Goa! prints alone with one ding',
        4: 'signature shot: the Dockerfile lines drop into a steel tiffin box; the lid snaps shut on builds and opens on runs, and the words rise out',
        5: 'label FILE 2 REPLACES FILE 1; the RUN line turns tomato as the change',
        6: 'window pop from the code panel; commands type at reading speed',
        7: 'punch-in on each number as it is spoken',
        8: 'music stops; 1.0 s silence, then the buzzer; impact frame on CDM; error holds about 9 s',
        9: 'a breath after the turn',
        10: 'parallax background shapes',
        11: 'echo: the tiffin box opens one last time before the next-episode card',
    },
))
