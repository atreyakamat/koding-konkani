"""Run the samples of the pilot episodes with the real tools, and check them without the tools.

Each live runner returns the text that the Bible shows (output, compiler message, tool error),
normalised so that it does not change from run to run (no timestamps, ids, hashes or paths).

Live runners need these tools on PATH:
  java       javac + java (JDK 21)
  docker     a running Docker engine (Docker Desktop on the PC)
  kubernetes Docker, plus the k3s image (a real Kubernetes API server in one container)
  jenkins    Docker, plus the jenkins/jenkinsfile-runner image (real Jenkins pipeline engine)
  sonarqube  Docker, plus the SonarQube Community Build and SonarScanner CLI images

Static checks need only Python and PyYAML. They run every time, also when a live tool is missing.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

TIMEOUT = 600
LC = dict(os.environ, LC_ALL="C.UTF-8", LANG="C.UTF-8")

K3S_IMAGE = "rancher/k3s:v1.34.3-k3s1"  # newer k3s kubelets refuse hosts with cgroup v1
K3S_NAME = "kk-pilot-k3s"
JFR_IMAGE = "jenkins/jenkinsfile-runner:latest"
SONAR_IMAGE = "sonarqube:26.12.0.136340-community"
SCANNER_IMAGE = "sonarsource/sonar-scanner-cli:12.5"
SONAR_NET = "kk-pilot-sonar"
SONAR_NAME = "kk-pilot-sonarqube"


class Unavailable(Exception):
    """The live tool for a sample is not on this machine."""


def _run(cmd: list[str], cwd: Path | None = None, stdin: str | None = None, timeout: int = TIMEOUT) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, input=stdin, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout, env=LC)


def norm(s: str) -> str:
    s = s.replace("\r\n", "\n").replace("\u2018", "'").replace("\u2019", "'")
    return "\n".join(line.rstrip() for line in s.rstrip("\n").split("\n")) if s.strip() else ""


def have(tool: str) -> bool:
    return shutil.which(tool) is not None


def docker_up() -> bool:
    if not have("docker"):
        return False
    try:
        return _run(["docker", "info", "--format", "{{.ServerVersion}}"], timeout=30).returncode == 0
    except subprocess.TimeoutExpired:
        return False


def _workdir(files: dict[str, str]) -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="kk-pilot-"))
    for name, body in files.items():
        p = tmp / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body, encoding="utf-8", newline="\n")
        p.chmod(0o644)
    tmp.chmod(0o777)  # containers that run as a non-root user (SonarScanner) must read and write here
    return tmp


# ------------------------------------------------------------------------------------------- Java
def java_run(src: str, file: str, mode: str = "run") -> dict:
    """mode run: must compile with no warning (-Xlint:all) and exit 0. mode compile: must fail to compile.
    mode runtime: must compile and exit non-zero."""
    if not (have("javac") and have("java")):
        raise Unavailable("javac and java (JDK 21)")
    tmp = _workdir({file: src})
    try:
        cls = file.rsplit(".", 1)[0]
        c = _run(["javac", "-Xlint:all", file], cwd=tmp)
        cout = norm(c.stderr)
        cout = "\n".join(line for line in cout.split("\n") if not line.startswith("Picked up JAVA_TOOL_OPTIONS"))
        if mode == "compile":
            if c.returncode == 0:
                raise SystemExit(f"{file}: the bug code compiled, but the Bible says it must not")
            return {"shown": cout, "label": "Compiler output (exactly as javac prints it):"}
        if c.returncode != 0 or cout:
            raise SystemExit(f"{file}: does not compile cleanly:\n{cout}")
        r = _run(["java", cls], cwd=tmp, timeout=30)
        err = "\n".join(line for line in norm(r.stderr).split("\n") if not line.startswith("Picked up JAVA_TOOL_OPTIONS"))
        if mode == "runtime":
            if r.returncode == 0:
                raise SystemExit(f"{file}: the runtime bug did not fail")
            return {"shown": err, "label": "Program error output (exactly as java prints it):"}
        if r.returncode != 0:
            raise SystemExit(f"{file}: exit code {r.returncode}\n{err}")
        return {"shown": norm(r.stdout)}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def java_version() -> str:
    if not have("java"):
        return ""
    r = _run(["java", "-version"])
    first = [line for line in r.stderr.split("\n") if "version" in line]
    return first[0].strip() if first else ""


# ----------------------------------------------------------------------------------------- Docker
def docker_build_run(files: dict[str, str], tag: str, mode: str = "run") -> dict:
    """mode run: build must pass; return what `docker run --rm` prints. mode build: build must fail;
    return the ERROR lines of the build."""
    if not docker_up():
        raise Unavailable("a running Docker engine")
    tmp = _workdir(files)
    image = f"kk-pilot-{tag}"
    try:
        b = _run(["docker", "build", "--progress=plain", "-t", image, "."], cwd=tmp)
        if mode == "build":
            if b.returncode == 0:
                raise SystemExit(f"{tag}: the bug Dockerfile built, but the Bible says it must fail")
            lines = [line for line in norm(b.stderr).split("\n") if line.startswith(("Dockerfile:", "ERROR:"))]
            return {"shown": "\n".join(lines), "label": "Build output (the error lines, exactly as docker build prints them):"}
        if b.returncode != 0:
            raise SystemExit(f"{tag}: docker build failed:\n{b.stderr[-2000:]}")
        r = _run(["docker", "run", "--rm", image], timeout=120)
        if r.returncode != 0:
            raise SystemExit(f"{tag}: docker run failed:\n{r.stderr}")
        return {"shown": norm(r.stdout)}
    finally:
        _run(["docker", "rmi", "-f", image])
        shutil.rmtree(tmp, ignore_errors=True)


def docker_version() -> str:
    if not docker_up():
        return ""
    return "Docker Engine " + _run(["docker", "info", "--format", "{{.ServerVersion}}"]).stdout.strip()


# ------------------------------------------------------------------------------------- Kubernetes
def _k3s() -> None:
    if not docker_up():
        raise Unavailable("a running Docker engine for the k3s API server")
    st = _run(["docker", "inspect", "-f", "{{.State.Running}}", K3S_NAME])
    if st.stdout.strip() != "true":
        _run(["docker", "rm", "-f", K3S_NAME])
        r = _run(["docker", "run", "-d", "--privileged", "--name", K3S_NAME, K3S_IMAGE, "server",
                  "--disable=traefik", "--disable=metrics-server"])
        if r.returncode != 0:
            raise Unavailable(f"k3s container: {r.stderr.strip()}")
    for _ in range(90):
        if _run(["docker", "inspect", "-f", "{{.State.Running}}", K3S_NAME]).stdout.strip() != "true":
            raise Unavailable("k3s container stopped: " + _run(["docker", "logs", "--tail", "3", K3S_NAME]).stderr.strip()[-400:])
        if _run(["docker", "exec", K3S_NAME, "kubectl", "get", "--raw", "/readyz"]).stdout.strip() == "ok":
            # The default service account appears a few seconds after the API server is ready.
            if _run(["docker", "exec", K3S_NAME, "kubectl", "get", "serviceaccount", "default"]).returncode == 0:
                return
        time.sleep(2)
    raise Unavailable("k3s API server did not become ready")


def k8s_dry_run(src: str, file: str, mode: str = "apply") -> dict:
    """Server-side dry run against a real Kubernetes API server. Nothing is created.
    mode apply: must pass. mode error: must fail; return the error, as kubectl prints it."""
    _k3s()
    r = _run(["docker", "exec", "-i", K3S_NAME, "sh", "-c", f"cd /tmp && cat > {file} && kubectl apply --dry-run=server -f {file}"],
             stdin=src, timeout=120)
    out = norm(r.stdout + r.stderr)
    if mode == "error":
        if r.returncode == 0:
            raise SystemExit(f"{file}: the bug manifest applied, but the Bible says it must fail")
        return {"shown": out, "label": "Tool output (exactly as kubectl prints it):"}
    if r.returncode != 0:
        raise SystemExit(f"{file}: server dry run failed:\n{out}")
    return {"shown": out}


def k8s_version() -> str:
    try:
        _k3s()
    except Unavailable:
        return ""
    r = _run(["docker", "exec", K3S_NAME, "kubectl", "version", "-o", "json"])
    try:
        return "Kubernetes API server " + json.loads(r.stdout)["serverVersion"]["gitVersion"]
    except (ValueError, KeyError):
        return ""


# ---------------------------------------------------------------------------------------- Jenkins
def jenkins_run(src: str, job: str, mode: str = "run") -> dict:
    """Run a Jenkinsfile with the real pipeline engine (jenkinsfile-runner).
    mode run: must finish with SUCCESS; return the console from Start of Pipeline to Finished.
    mode error: must fail; return the WorkflowScript error lines."""
    if not docker_up():
        raise Unavailable("a running Docker engine for jenkinsfile-runner")
    tmp = _workdir({"Jenkinsfile": src})
    try:
        r = _run(["docker", "run", "--rm", "-v", f"{tmp}:/workspace", JFR_IMAGE], timeout=600)
        log = norm(r.stdout + "\n" + r.stderr)
        if mode == "error":
            if "Finished: SUCCESS" in log:
                raise SystemExit(f"{job}: the bug pipeline passed, but the Bible says it must fail")
            keep, on = [], False
            for line in log.split("\n"):
                if line.startswith("WorkflowScript:") or line.startswith("org.codehaus.groovy.control.MultipleCompilationErrorsException"):
                    on = True
                if on:
                    if re.match(r"^\s+at ", line) or line.startswith("\tat "):
                        break
                    keep.append(line)
            shown = "\n".join(keep).strip()
            if not shown:
                raise SystemExit(f"{job}: no WorkflowScript error found:\n{log[-3000:]}")
            return {"shown": shown, "label": "Console output (the error lines, exactly as Jenkins prints them):"}
        if "Finished: SUCCESS" not in log:
            raise SystemExit(f"{job}: the pipeline did not finish with SUCCESS:\n{log[-3000:]}")
        start = log.index("[Pipeline] Start of Pipeline")
        end = log.index("Finished: SUCCESS") + len("Finished: SUCCESS")
        body = log[start:end]
        body = body.replace("Running on Jenkins in /build", f"Running on Jenkins in /var/jenkins_home/workspace/{job}")
        # jenkinsfile-runner prints the sh step's command with a "+" line, like Jenkins. Keep it.
        return {"shown": body}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def jenkins_version() -> str:
    if not docker_up():
        return ""
    r = _run(["docker", "run", "--rm", "--entrypoint", "sh", JFR_IMAGE, "-c", "ls /app/jenkins/WEB-INF/lib | grep jenkins-core"])
    m = re.search(r"jenkins-core-([\d.]+)\.jar", r.stdout)
    return f"Jenkins core {m.group(1)} (jenkinsfile-runner)" if m else ""


# -------------------------------------------------------------------------------------- SonarQube
def _sonar_url() -> str:
    r = _run(["docker", "inspect", "-f", f"{{{{(index .NetworkSettings.Networks \"{SONAR_NET}\").IPAddress}}}}", SONAR_NAME])
    return f"http://{r.stdout.strip()}:9000"


def _http(url: str, data: bytes | None = None, auth: tuple[str, str] | None = None) -> str:
    req = urllib.request.Request(url, data=data, method="POST" if data is not None else "GET")
    if auth:
        import base64
        req.add_header("Authorization", "Basic " + base64.b64encode(f"{auth[0]}:{auth[1]}".encode()).decode())
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # local container: no proxy
    with opener.open(req, timeout=30) as resp:
        return resp.read().decode("utf-8")


def _sonar() -> str:
    """Start SonarQube (H2 database, for checks only) and wait until it is UP. Returns its URL."""
    if not docker_up():
        raise Unavailable("a running Docker engine for SonarQube")
    _run(["docker", "network", "create", SONAR_NET])
    st = _run(["docker", "inspect", "-f", "{{.State.Running}}", SONAR_NAME])
    if st.stdout.strip() != "true":
        _run(["docker", "rm", "-f", SONAR_NAME])
        r = _run(["docker", "run", "-d", "--name", SONAR_NAME, "--network", SONAR_NET, SONAR_IMAGE])
        if r.returncode != 0:
            raise Unavailable(f"SonarQube container: {r.stderr.strip()}")
    url = _sonar_url()
    for _ in range(150):
        try:
            if json.loads(_http(url + "/api/system/status"))["status"] == "UP":
                return url
        except Exception:  # noqa: BLE001 - not up yet
            pass
        time.sleep(2)
    raise Unavailable("SonarQube did not reach status UP")


def sonar_status() -> dict:
    """What GET /api/system/status returns, with the server id removed (it changes on every install)."""
    url = _sonar()
    d = json.loads(_http(url + "/api/system/status"))
    d["id"] = "<server id>"
    return {"shown": json.dumps(d)}


def _token(url: str) -> str:
    name = f"kk-pilot-{int(time.time())}"
    d = json.loads(_http(f"{url}/api/user_tokens/generate?name={name}", data=b"", auth=("admin", "admin")))
    return d["token"]


def sonar_scan(files: dict[str, str], mode: str = "run") -> dict:
    """Run SonarScanner CLI in a container on the project files. The token is made on the fly for
    this check and never written to a file. mode run: must end with EXECUTION SUCCESS.
    mode error: must end with EXECUTION FAILURE; return the ERROR lines."""
    url = _sonar()
    tok = _token(url)
    tmp = _workdir(files)
    try:
        # The token goes in through the environment only ("-e SONAR_TOKEN" copies it from this process).
        r = subprocess.run(
            ["docker", "run", "--rm", "--network", SONAR_NET, "-e", f"SONAR_HOST_URL=http://{SONAR_NAME}:9000",
             "-e", "SONAR_TOKEN", "-v", f"{tmp}:/usr/src", SCANNER_IMAGE],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900,
            env=dict(LC, SONAR_TOKEN=tok))
        log = norm(r.stdout + "\n" + r.stderr)
        lines = [re.sub(r"^\d\d:\d\d:\d\d\.\d{3} ", "", line) for line in log.split("\n")]
        if mode == "error":
            if "EXECUTION SUCCESS" in log:
                raise SystemExit("the bug scan passed, but the Bible says it must fail")
            keep = [line for line in lines if line.startswith(("ERROR", "EXECUTION FAILURE"))]
            keep = [line for line in keep if "Re-run SonarScanner" not in line]
            return {"shown": "\n".join(keep), "label": "Scanner output (the error lines, exactly as SonarScanner prints them):"}
        if "EXECUTION SUCCESS" not in log:
            raise SystemExit(f"the scan failed:\n{log[-3000:]}")
        keep = [line for line in lines if "ANALYSIS SUCCESSFUL" in line or "EXECUTION SUCCESS" in line]
        keep = [line.replace(f"http://{SONAR_NAME}:9000", "http://localhost:9000") for line in keep]
        return {"shown": "\n".join(keep)}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def compose_config(src: str) -> None:
    """Check a compose file with `docker compose config` (parses and validates it; starts nothing)."""
    if not docker_up():
        raise Unavailable("a running Docker engine for docker compose")
    tmp = _workdir({"compose.yaml": src})
    try:
        r = _run(["docker", "compose", "config", "-q"], cwd=tmp)
        if r.returncode != 0:
            raise SystemExit(f"compose.yaml does not validate:\n{r.stderr}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def sonar_version() -> str:
    try:
        url = _sonar()
    except Unavailable:
        return ""
    return "SonarQube Community Build " + json.loads(_http(url + "/api/system/status"))["version"]


# ----------------------------------------------------------------------------- static (no tools)
DOCKERFILE_INSTRUCTIONS = {"FROM", "RUN", "CMD", "LABEL", "EXPOSE", "ENV", "ADD", "COPY", "ENTRYPOINT", "VOLUME",
                           "USER", "WORKDIR", "ARG", "ONBUILD", "STOPSIGNAL", "HEALTHCHECK", "SHELL", "MAINTAINER"}


def static_check(lang: str, src: str, expect_ok: bool = True) -> list[str]:
    """Quick checks that need no live tool. Returns problems. A bug sample (expect_ok False) is allowed
    to fail; its problems are not reported."""
    probs: list[str] = []
    if lang == "yaml":
        try:
            import yaml
        except ImportError:  # PyYAML is optional; the live checks still validate every manifest
            print("  note: PyYAML is not installed, so the quick YAML parse is skipped", file=sys.stderr)
            return []
        try:
            docs = [d for d in yaml.safe_load_all(src) if d is not None]
        except yaml.YAMLError as e:
            return [f"YAML does not parse: {e}"]
        for d in docs:
            if isinstance(d, dict) and "kind" in d:
                for key in ("apiVersion", "kind", "metadata"):
                    if key not in d:
                        probs.append(f"Kubernetes object lacks {key}")
                if not (d.get("metadata") or {}).get("name"):
                    probs.append("Kubernetes object lacks metadata.name")
    elif lang == "dockerfile":
        for n, line in enumerate(src.split("\n"), 1):
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            word = s.split()[0].upper()
            if word not in DOCKERFILE_INSTRUCTIONS:
                probs.append(f"line {n}: unknown instruction {s.split()[0]!r}")
            elif s.split()[0] != word:
                probs.append(f"line {n}: write instructions in capitals ({s.split()[0]})")
        if not src.lstrip().startswith(("FROM", "ARG", "#")):
            probs.append("a Dockerfile must start with FROM")
    elif lang == "groovy":
        depth = 0
        for ch in re.sub(r"'[^'\n]*'|\"[^\"\n]*\"", "", src):
            depth += {"{": 1, "}": -1}.get(ch, 0)
            if depth < 0:
                probs.append("a closing brace has no opening brace")
                break
        if depth > 0:
            probs.append("a brace is not closed")
        if not src.lstrip().startswith("pipeline {"):
            probs.append("a declarative Jenkinsfile starts with pipeline {")
        for need in ("agent", "stages", "stage(", "steps"):
            if need not in src:
                probs.append(f"declarative pipeline lacks {need}")
    elif lang == "properties":
        for n, line in enumerate(src.split("\n"), 1):
            s = line.strip()
            if s and not s.startswith(("#", "!")) and not re.match(r"^[\w.\-]+\s*[=:]", s):
                probs.append(f"line {n}: not a key=value line")
    elif lang in ("shell", "bash", "sh"):
        r = subprocess.run(["bash", "-n"], input=src, capture_output=True, text=True)
        if r.returncode != 0:
            probs.append("shell syntax: " + r.stderr.strip())
    return probs if expect_ok else []
