import os, pty, time, select, json, sys
repo = sys.argv[1]; out = sys.argv[2]
events = []; t0 = time.time()
pid, fd = pty.fork()
if pid == 0:
    os.chdir(repo)
    env = dict(os.environ, TERM="xterm-256color", PS1="PS C:\\proyectos\\pokebattle-ai> ", PYTHONPATH=os.path.dirname(os.path.abspath(__file__)), COLUMNS="96", LINES="30")
    os.execvpe("bash", ["bash", "--norc", "--noprofile", "-i"], env)
import fcntl, termios, struct
fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 30, 96, 0, 0))
def pump(dur):
    end = time.time() + dur
    while time.time() < end:
        r, _, _ = select.select([fd], [], [], 0.02)
        if r:
            try: d = os.read(fd, 65536)
            except OSError: return
            events.append([time.time() - t0, d.decode("utf-8", "replace")])
def type_(s, cps=0.11):
    for ch in s:
        os.write(fd, ch.encode()); pump(cps)
pump(1.5)
type_("python main.py"); pump(0.5); os.write(fd, b"\r"); pump(1.5)
type_("128"); pump(0.6); os.write(fd, b"\r"); pump(12)
type_("s"); pump(0.5); os.write(fd, b"\r"); pump(1.2)
type_("150"); pump(0.6); os.write(fd, b"\r"); pump(12)
type_("n"); pump(0.5); os.write(fd, b"\r"); pump(2.5)
json.dump(events, open(out, "w"))
