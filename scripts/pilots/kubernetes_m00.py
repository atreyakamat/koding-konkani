"""Kubernetes course, pilot episode: EP 01 Hello, Kubernetes! (module 0, Meet Kubernetes).

Every manifest is checked with a server-side dry run against a real Kubernetes API server (k3s in Docker).
The pod log and the `kubectl get pods` table are written, not run: they need a cluster that can start pods
(kind on Atreya's PC). docs/pilots/README.md lists the steps to capture them for real.
"""
import runners

COURSE = dict(
    key="kubernetes", name="Kubernetes", bible="kubernetes-bible", series="Kubernetes for Beginners", fence="yaml",
    hashtag="kubernetes",
    intro_line="Every manifest passed `kubectl apply --dry-run=server` on a real Kubernetes API server; pod output marked \"written, not run\" needs a kind cluster.",
    base_tags=["kubernetes", "kubernetes for beginners", "k8s", "kubernetes tutorial", "koding konkani",
               "devops for beginners", "first year engineering", "coding in goa", "learn kubernetes"],
)
MODULE = {"id": 0, "name": "Meet Kubernetes", "range": "1–4", "colours": "Mint + Tomato", "bg": "mint"}
EPISODES = []

DEPLOY = '''
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  replicas: 3
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
        - name: web
          image: nginx:1.27-alpine
'''


def dry(file, mode="apply"):
    return lambda s: {**runners.k8s_dry_run(s, file, mode), "tool": runners.k8s_version()}


EPISODES.append(dict(
    n=1, title="Hello, Kubernetes!", spoken="your first pod", yt="Your First Kubernetes Pod: Hello, Kubernetes",
    thumb="HELLO, KUBERNETES!", vis="a ship captain's wheel with three small containers on a ship",
    goals=["say what a cluster, a node and a pod are", "write a pod in YAML", "ask for three copies with a Deployment"],
    tags=["hello world kubernetes", "first pod", "what is kubernetes", "kubectl apply", "deployment yaml"],
    analogy="the harbour master at Mormugao port, who decides which ship goes to which dock",
    c_pts=["A cluster is a group of computers", "A pod runs one or more containers", "A Deployment keeps the right number of pods alive"],
    hook="Ask for three copies. Kubernetes keeps all three alive.",
    intro="Ask Kubernetes for three copies of a web server, and it keeps all three alive. "
          "Today you write your first pod and your first Deployment. I speak slowly on purpose. If that feels slow, set the video speed to one point five.",
    concept="Docker runs containers on one computer. Big apps need many containers on many computers. "
            "Somebody must decide where each container runs. Somebody must restart a container when it crashes.\n"
            "Kubernetes does that work. A group of computers is a cluster. Each computer in the cluster is a node. "
            "Kubernetes runs your containers inside pods, and it places the pods on the nodes.\n"
            "Think of the harbour master at Mormugao port. Ships arrive all day. "
            "The harbour master decides which ship goes to which dock. When a dock is full, the next ship goes to another one.\n"
            "You do not give Kubernetes orders one by one. You describe what you want in a YAML file. "
            "Kubernetes compares your file with the cluster, and it fixes every difference.",
    A=dict(id="pod", file="pod.yaml", label="Your first pod", on="a pod that runs busybox and prints Namaskar, Goa!",
           src='''
apiVersion: v1
kind: Pod
metadata:
  name: hello
spec:
  restartPolicy: Never
  containers:
    - name: hello
      image: busybox:1.37
      command: ["echo", "Namaskar, Goa!"]
''', run=dry("pod.yaml"),
           written="Namaskar, Goa!",
           note="the server dry run passed on the real API server; the log line above is written, not run, so capture it on kind with `kubectl logs hello`",
           narr="[HL: apiVersion: v1] YAML files use keys and values, with a colon between them. "
                "The first key names the version of the Kubernetes language. A pod uses version one. "
                "[HL: kind: Pod] The kind says what you want. Here we want a pod. "
                "[HL: name: hello] Every object needs a name. This pod has the name hello. "
                "[HL: restartPolicy] This line says do not restart the pod. Our pod prints one line and stops. "
                "[HL: image: busybox] The image is busybox, a tiny Linux toolbox. "
                "[HL: command:] The command is echo. It prints the words Namaskar, Goa. "
                "[HL: containers:] Look at the spaces at the start of each line. YAML uses them to group the keys. "
                "Use two spaces for each level, and never use tabs."),
    ill=dict(label="Cluster, nodes and pods",
             on="a cluster with two nodes; each node holds pods; each pod holds a container",
             data={"kind": "graph", "layout": "tree",
                   "nodes": [{"id": "c", "label": "Cluster", "sub": "the whole port"},
                             {"id": "n1", "label": "Node 1", "sub": "one computer"},
                             {"id": "n2", "label": "Node 2", "sub": "one computer"},
                             {"id": "p1", "label": "Pod web-1", "sub": "nginx"},
                             {"id": "p2", "label": "Pod web-2", "sub": "nginx"},
                             {"id": "p3", "label": "Pod web-3", "sub": "nginx"}],
                   "edges": [{"from": "c", "to": "n1"}, {"from": "c", "to": "n2"},
                             {"from": "n1", "to": "p1"}, {"from": "n1", "to": "p2"}, {"from": "n2", "to": "p3"}]},
             narr="Here is the whole picture. At the top is the cluster. It is the whole port. "
                  "Under the cluster are the nodes. Each node is one computer, like one dock. "
                  "Under each node are the pods. A pod is the smallest thing that Kubernetes runs. "
                  "Inside each pod is a container, like the Docker containers from the other course. "
                  "Kubernetes chose these places, not you. If node two stops, Kubernetes moves its pod to node one."),
    B=dict(id="deployment", file="deployment.yaml", label="Three copies with a Deployment",
           on="a Deployment that keeps three nginx pods running", src=DEPLOY, run=dry("deployment.yaml"),
           written="NAME                   READY   STATUS    RESTARTS   AGE\n"
                   "web-6d4cf56db6-4lqzs   1/1     Running   0          20s\n"
                   "web-6d4cf56db6-9ftbn   1/1     Running   0          20s\n"
                   "web-6d4cf56db6-xk8vt   1/1     Running   0          20s",
           note="the server dry run passed on the real API server; the table above is written, not run, so capture it on kind with `kubectl get pods` (the pod names change every time)",
           narr="[HL: kind: Deployment] A Deployment looks after a group of pods for you. "
                "[HL: apiVersion: apps/v1] It lives in a different part of the Kubernetes language, apps version one. "
                "[HL: replicas: 3] Replicas is the number of copies. We ask for three. "
                "[HL: matchLabels] The selector tells the Deployment which pods belong to it. "
                "[HL: app: web] Every pod gets the label app web, so the selector finds all three. "
                "[HL: image: nginx] Each pod runs nginx, a small web server. "
                "If one pod crashes, the Deployment sees two pods. It starts a new one, so the number is three again."),
    term_on="Terminal: kubectl apply -f deployment.yaml then kubectl get pods",
    term_narr="Send the file to the cluster with cube control apply. "
              "Then ask for the list of pods with cube control get pods. "
              "Three pods appear. Each name starts with web, and then comes a random part. "
              "Wait a few seconds, and the status of all three becomes Running.",
    term_short="Send the file to the cluster with cube control apply. "
               "Then ask for the list of pods. Three pods appear, and each one is Running.",
    s3_title="Three copies with a Deployment",
    recap=["A cluster is a group of computers, and each computer is a node.",
           "A pod is the smallest thing that Kubernetes runs.",
           "You describe what you want in a YAML file.",
           "A Deployment keeps the right number of pods alive."],
    bug=dict(title="The wrong API version", file="deployment.yaml", kind="apply", tool_name="kubectl apply",
             wrong_note="the Deployment says apiVersion v1, the version of a pod",
             wrong=DEPLOY.replace("apiVersion: apps/v1", "apiVersion: v1"),
             fixed_note="the Deployment uses apps/v1 again", fixed=DEPLOY,
             run_wrong=dry("deployment.yaml", "error"), run_fixed=dry("deployment.yaml"),
             note="kubectl apply --dry-run=server against the real API server",
             why="Each kind lives in one group of the API. Pods are in version one, but Deployments are in apps version one. So Kubernetes finds no Deployment in plain version one.",
             narr="Bug of the Day. Look at the first line. It says version one, the version of a pod. "
                  "But a Deployment lives in apps version one. "
                  "Cube control stops and shows an error. It says no matches for kind Deployment in version one. "
                  "Kubernetes looked for a Deployment in the wrong place, and found nothing. "
                  "Add the word apps and a slash before the version, and the file works. "
                  "Here is a tip. When you are not sure, ask cube control explain, with the name of the kind. "
                  "It shows the right version at the top."),
    pun="My pods keep crashing, but Kubernetes restarts them every time. I wish my exams worked like that.",
    task="run five copies", challenge="Change the Deployment so that it runs five copies of the web server.",
    answer="Change the replicas line from three to five, and apply the file again. "
           "Kubernetes starts two more pods, and the list shows five.",
    next_line="Next: EP 02 · Your first cluster with kind", next_say="Today Kubernetes kept your three copies alive. Next time, we build a small cluster on your own computer with kind.",
    moves={
        1: 'hook spoken in the first 3 s; speed tip chip shows for 3 s in the first 10 s',
        2: 'slow push across Mormugao port; parallax on the ships',
        3: 'focus pull on each key; the leading spaces glow when the narrator talks about them',
        4: 'nodes pop in, edges draw on as each level is named',
        5: 'signature shot: three pods dock on replicas three; one sinks with an impact frame on crashes, and a new one sails in on starts a new one',
        6: 'window pop from the code panel; commands type at reading speed',
        7: 'punch-in on each number as it is spoken',
        8: 'music stops; 1.0 s silence, then the buzzer; impact frame on v1; only the part from no matches on is bright; error holds about 10 s',
        9: 'a breath after the turn',
        10: 'parallax background shapes',
        11: 'echo: five ships dock in the port before the next-episode card',
    },
))
