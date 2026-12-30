"""Code from the first self-hosted Plank still compiles: every example and test as it was then, with today's plank, same output.
`python3 tools/compat.py [plank]`. Run it alone: some programs keep a scratch file in /tmp."""
import glob, os, subprocess, sys, tempfile

FIRST = "8bb355bf566efebb54eef3d56e5d6bb0d4c011c2"  # the first self-hosted Plank
plank = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "./plank")
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
old = tempfile.mkdtemp()
tar = subprocess.run(["git", "archive", FIRST], capture_output=True, check=True).stdout
subprocess.run(["tar", "-x", "-C", old], input=tar, check=True)
os.chdir(old)

fails = 0
programs = sorted(glob.glob("examples/*.pk") + glob.glob("apps/*.pk") + glob.glob("tests/*.pk"))
for src in programs:
    want = "ok\n" if src.startswith("tests/") else open(src[:-3] + ".out").read()
    got = subprocess.run([plank, "run", src], capture_output=True, text=True)
    if got.returncode or got.stdout != want:
        fails += 1
        print("FAIL " + src + "\n" + got.stdout + got.stderr)
print(f"{len(programs) - fails} of {len(programs)} programs from the first self-hosted Plank run as they did")
sys.exit(1 if fails else 0)
