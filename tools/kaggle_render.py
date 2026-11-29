"""Renders the art on Kaggle's free graphics card (owner request, 2026-11-29) and saves what changed to GitHub on
a new branch, kaggle-render-<UTC date>-<time>, for a session to check and open a pull request.

One-time setup (the owner, from a phone):
 1. kaggle.com: make an account and verify a phone number (Settings); that unlocks GPUs and the internet.
 2. github.com: Settings > Developer settings > Personal access tokens > Fine-grained tokens > Generate new token:
    resource owner mir-reborn-project, only the mir-reborn-v2 repository, Repository permissions > Contents
    "Read and write". Copy the token.
 3. Kaggle: Create > New Notebook. In its settings: Accelerator "GPU T4 x2", Internet on. Add-ons > Secrets >
    Add secret: label GITHUB_TOKEN, the token as its value, attached to this notebook.
 4. Replace the notebook's first cell with the cell below.
Each time: set COMMAND to what a session asks for, then Save Version > Save & Run All, and close the page: it runs
on its own (Kaggle allows 12 hours a run, about 30 GPU hours a week). The run's log names the branch it saved.

    # Mir Reborn: render on Kaggle's graphics card (the steps are in tools/kaggle_render.py)
    COMMAND = "python3 tools/render_rocks.py"
    BRANCH = "main"
    import os, urllib.request
    from kaggle_secrets import UserSecretsClient
    os.environ.update(GITHUB_TOKEN=UserSecretsClient().get_secret("GITHUB_TOKEN"), MIR_COMMAND=COMMAND, MIR_BRANCH=BRANCH)
    url = "https://api.github.com/repos/mir-reborn-project/mir-reborn-v2/contents/tools/kaggle_render.py?ref=" + BRANCH
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
                                               "Accept": "application/vnd.github.raw"})
    exec(urllib.request.urlopen(req).read().decode())

What it does: clones BRANCH (depth 1; the token is handed to git by GIT_ASKPASS, never written or printed), makes a
venv with Python 3.13 and bpy 5.3.0 by uv (Kaggle's own Python is older), checks Blender sees the GPU, runs
COMMAND with RENDER_GPU=1 (tools/render_device.py), then commits what changed under tiles/ items/ sprites/ data/,
keeps a zip of those files in the run's Output (/kaggle/working/renders.zip) and pushes the branch.
For a test elsewhere: MIR_REPO_URL (another clone source, e.g. file:///path/bare.git), MIR_NO_PUSH=1,
MIR_SKIP_INSTALL=1 (use this Python as it is), MIR_ALLOW_CPU=1 (go on without a GPU), MIR_WORK (default /tmp/mir).
"""
import datetime
import os
import shutil
import subprocess
import sys
import time
import zipfile

REPO = "mir-reborn-project/mir-reborn-v2"
PYTHON, BPY = "3.13", "5.3.0"            # what the renders are made with (the cloud environment's `pip install bpy`)
ART = ["tiles", "items", "sprites", "data"]  # where the render scripts write
LIBS = "libxrender1 libxxf86vm1 libxfixes3 libxi6 libxkbcommon0 libsm6 libgl1 libegl1"  # what bpy needs on a bare Linux


def run(cmd, cwd=None, env=None, check=True):
    """Runs a shell command, printing its output as it comes (a notebook shows only what Python prints)."""
    p = subprocess.Popen(cmd, shell=True, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, bufsize=1)
    for line in p.stdout:
        print(line, end="", flush=True)
    p.wait()
    if check and p.returncode:
        raise RuntimeError("`%s` failed (exit %d); its output is above" % (cmd[:60], p.returncode))
    return p.returncode


def git_env(work):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    if os.environ.get("GITHUB_TOKEN"):
        ask = os.path.join(work, "askpass.sh")
        with open(ask, "w") as f:
            f.write('#!/bin/sh\necho "$GITHUB_TOKEN"\n')
        os.chmod(ask, 0o700)
        env["GIT_ASKPASS"] = ask
    return env


def install(work):
    """The venv's python (Python 3.13 with bpy and Pillow), made once per session."""
    if os.environ.get("MIR_SKIP_INSTALL"):
        return sys.executable
    venv = os.path.join(work, "venv")
    py = os.path.join(venv, "bin", "python")
    if not os.path.exists(py):
        run("%s -m pip install -q uv" % sys.executable)
        run("%s -m uv venv -q --python %s %s" % (sys.executable, PYTHON, venv))
        run("%s -m uv pip install -q --python %s bpy==%s pillow" % (sys.executable, py, BPY))
    if run(py + ' -c "import bpy"', check=False):
        print("Blender needs some system libraries; installing them.", flush=True)
        run("apt-get update -qq && apt-get install -y -qq " + LIBS, check=False)
        run(py + ' -c "import bpy"')
    return py


def main():
    command = os.environ.get("MIR_COMMAND", "").strip()
    branch = os.environ.get("MIR_BRANCH", "main").strip()
    work = os.environ.get("MIR_WORK", "/tmp/mir")
    if not command:
        raise RuntimeError("Set COMMAND in the cell: what to render, e.g. python3 tools/render_rocks.py")
    os.makedirs(work, exist_ok=True)
    genv = git_env(work)
    print("Rendering `%s` from branch %s" % (command, branch), flush=True)

    repo = os.path.join(work, "repo")
    shutil.rmtree(repo, ignore_errors=True)
    url = os.environ.get("MIR_REPO_URL") or "https://x-access-token@github.com/%s.git" % REPO
    if run("git clone -q --depth 1 --branch %s %s %s" % (branch, url, repo), env=genv, check=False):
        raise RuntimeError("Couldn't get the project from GitHub. Check the notebook's Internet is on and the "
                           "GITHUB_TOKEN secret is attached and can read %s." % REPO)

    py = install(work)
    renv = dict(genv, RENDER_GPU="1", PYTHONUNBUFFERED="1",
                PATH=os.path.dirname(py) + os.pathsep + os.environ.get("PATH", ""))
    run("nvidia-smi -L", check=False)
    probe = "import sys; sys.path.insert(0, 'tools'); import bpy, render_device; print(render_device.use(bpy.context.scene))"
    out = subprocess.run([py, "-c", probe], cwd=repo, env=renv, capture_output=True, text=True).stdout.strip()
    device = out.splitlines()[-1] if out else "CPU"
    print("Blender renders on:", device, flush=True)
    if device == "CPU" and not os.environ.get("MIR_ALLOW_CPU"):
        raise RuntimeError("Blender found no graphics card. In the notebook's settings choose Accelerator "
                           "\"GPU T4 x2\", then run it again.")

    t0 = time.time()
    code = run(command, cwd=repo, env=renv, check=False)
    mins = (time.time() - t0) / 60
    print("\nThe render took %.1f minutes%s." % (mins, "" if code == 0 else " and FAILED (exit %d)" % code), flush=True)

    run("git add -A -- " + " ".join(ART), cwd=repo, env=genv)
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=repo).returncode == 0:
        print("Nothing changed, so nothing was saved.")
        return
    new = "kaggle-render-" + datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M")
    msg = os.path.join(work, "message.txt")
    with open(msg, "w") as f:
        f.write("Kaggle render: %s\n\nFrom %s on Kaggle (%s), %.0f minutes.%s\n" % (
            command, branch, device, mins, "" if code == 0 else " The command FAILED (exit %d): partial." % code))
    run('git -c user.name="Kaggle render" -c user.email=kaggle-render@users.noreply.github.com commit -q -F ' + msg,
        cwd=repo, env=genv)
    files = subprocess.run(["git", "show", "--name-only", "--pretty=format:", "HEAD"], cwd=repo,
                           capture_output=True, text=True).stdout.split()
    keep = "/kaggle/working" if os.path.isdir("/kaggle/working") else work
    with zipfile.ZipFile(os.path.join(keep, "renders.zip"), "w") as z:
        for f in files:
            if os.path.exists(os.path.join(repo, f)):
                z.write(os.path.join(repo, f), f)
    print("%d files changed (a copy is in renders.zip)." % len(files), flush=True)
    if os.environ.get("MIR_NO_PUSH"):
        print("MIR_NO_PUSH is set: not pushed.")
        return
    if run("git push -q origin HEAD:refs/heads/" + new, cwd=repo, env=genv, check=False):
        raise RuntimeError("Couldn't save to GitHub: the token needs Contents \"Read and write\". "
                           "The renders are in renders.zip in this run's Output.")
    print('\nSaved on GitHub as branch %s.\nIn a new Claude session: "Read PLAN.md. A Kaggle render is on branch '
          '%s: check it and open a pull request."' % (new, new))


if __name__ == "__main__":
    main()
