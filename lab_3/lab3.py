import os
import sys
import stat
import time
import getpass

def ensure_running_from_script_dir():
    try:
        script_path = os.path.realpath(__file__)
        script_dir = os.path.dirname(script_path)
    except NameError:
        return os.getcwd()
    cwd = os.getcwd()
    if os.path.normcase(os.path.realpath(cwd)) != os.path.normcase(script_dir):
        os.chdir(script_dir)
    return script_dir


def username():
    try:
        return os.getlogin()
    except Exception:
        return getpass.getuser()


def ts(t):
    return time.strftime("-%Y-%m-%d %H:%M:%S", time.localtime(t))[1:]


def copy_file(src, dst):
    s = os.open(src, os.O_RDONLY)
    st = os.fstat(s)
    mode = stat.S_IMODE(st.st_mode)
    d = os.open(dst, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, mode)
    while True:
        chunk = os.read(s, 1024 * 1024)
        if not chunk:
            break
        os.write(d, chunk)
    os.utime(dst, (st.st_atime, st.st_mtime))
    os.close(s)
    os.close(d)


def task1(name="demo.txt"):
    ensure_running_from_script_dir()
    with os.fdopen(os.open(name, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644), 'w', encoding='utf-8') as f:
        f.write("Hello\n")
    if not os.path.exists(os.path.join(os.getcwd(), name)):
        raise FileNotFoundError
    st = os.stat(name)
    old_mode = stat.S_IMODE(st.st_mode)
    os.chmod(name, 0o640)
    new_mode = stat.S_IMODE(os.stat(name).st_mode)
    return {
        "filename": name,
        "size": str(st.st_size),
        "atime": ts(st.st_atime),
        "mtime": ts(st.st_mtime),
        "user": username(),
        "old_mode": oct(old_mode),
        "new_mode": oct(new_mode)
    }


def task2(name="demo.txt"):
    ensure_running_from_script_dir()
    if not os.path.exists(name):
        task1(name)
    copy_name = "copy.txt"
    copy_file(name, copy_name)
    renamed = "renamed.txt"
    os.rename(copy_name, renamed)
    os.makedirs(os.path.join("nested", "a", "b"), exist_ok=True)
    moved = os.path.join("nested", "a", "b", renamed)
    os.replace(renamed, moved)
    tmp = "temp.txt"
    with os.fdopen(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644), 'w', encoding='utf-8') as f:
        f.write("tmp")
    new_place = os.path.join("nested", "a", "moved.txt")
    os.replace(tmp, new_place)
    for i in range(3):
        with os.fdopen(os.open(f"extra{i}.txt", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644), 'w') as f:
            f.write("x")
    root_list = os.listdir()
    cwd = os.getcwd()
    os.chdir(os.path.join("nested", "a", "b"))
    inside = os.listdir()
    os.chdir(cwd)
    os.makedirs("delme", exist_ok=True)
    os.rmdir("delme")
    os.makedirs(os.path.join("more", "c", "d"), exist_ok=True)
    for i in range(2):
        with os.fdopen(
                os.open(os.path.join("more", "c", "d", f"f{i}.txt"), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644),
                'w') as f:
            f.write("z")
    walk = []
    for root, dirs, files in os.walk(os.getcwd()):
        walk.append((root, dirs, files))
    return {
        "moved": moved,
        "new_place": new_place,
        "root_count": str(len(root_list)),
        "inside": ",".join(inside),
        "walk_count": str(len(walk))
    }


def list_processes():
    res = []
    if os.name == 'posix' and os.path.isdir('/proc'):
        for n in os.listdir('/proc'):
            if n.isdigit():
                pid = int(n)
                cmd = f"[pid {pid}]"
                p = f"/proc/{pid}/cmdline"
                try:
                    with open(p, 'rb') as f:
                        r = f.read().replace(b"\x00", b" ").strip()
                        if r:
                            cmd = r.decode(errors='ignore')
                except:
                    pass
                res.append((pid, cmd))
        return sorted(res)
    else:
        return [(os.getpid(), sys.executable)]


def proc_info(pid):
    info = {"pid": str(pid)}
    if os.name == 'posix' and os.path.isdir('/proc'):
        try:
            with open(f"/proc/{pid}/status") as f:
                info['status'] = f.read()
        except Exception as e:
            info['error'] = str(e)
    return info


def kill_proc(pid):
    try:
        os.kill(pid, 15 if os.name == 'posix' else 9)
        return "ok"
    except Exception as e:
        return str(e)


def change_nice(pid, val):
    if hasattr(os, 'setpriority') and hasattr(os, 'PRIO_PROCESS'):
        try:
            os.setpriority(os.PRIO_PROCESS, pid, val)
            return str(os.getpriority(os.PRIO_PROCESS, pid))
        except Exception as e:
            return str(e)
    return "no support"


def envs():
    return dict(os.environ)


def set_env(k, v):
    os.environ[k] = v


def sys_info():
    i = {'os': os.name, 'cwd': os.getcwd(), 'user': username(), 'cpu': str(os.cpu_count() or '')}
    if hasattr(os, 'uname'):
        u = os.uname()
        i.update({'sys': u.sysname, 'release': u.release})
    return i


def menu():
    ensure_running_from_script_dir()
    while True:
        print("a) процессы")
        print("b) инфо процесса")
        print("c) убить процесс")
        print("d) env")
        print("e) nice")
        print("f) система")
        print("g) выход")
        c = input().strip()
        if c == 'a':
            for pid, cmd in list_processes()[:30]:
                print(pid, cmd)
        elif c == 'b':
            pid = int(input())
            print(proc_info(pid))
        elif c == 'c':
            pid = int(input())
            print(kill_proc(pid))
        elif c == 'd':
            print(envs())
            if input("add? y/n").lower() == 'y':
                k = input("key:")
                v = input("val:")
                set_env(k, v)
        elif c == 'e':
            if not (hasattr(os, 'setpriority') and hasattr(os, 'PRIO_PROCESS')):
                print("no support")
                continue
            pid = int(input())
            v = int(input())
            print(change_nice(pid, v))
        elif c == 'f':
            print(sys_info())
        elif c == 'g':
            break


if __name__ == '__main__':
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        if arg == 'task1':
            print(task1())
        elif arg == 'task2':
            print(task2())
        elif arg == 'menu':
            menu()
