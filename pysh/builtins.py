"""
Built-in commands for pysh.

Built-in commands are handled directly by the shell, rather than by
running an external program. For example, 'cd' must be a built-in
because changing directory needs to affect the shell process itself.

Each built-in is a function that takes a list of string arguments.
Look at builtin_pwd below as a complete example to follow.
"""

import os
import sys
import psutil


# ---------------------------------------------------------------------------
# Example built-in: pwd
# ---------------------------------------------------------------------------


def builtin_pwd(args):
    """
    Print the current working directory.

    Uses os.getcwd() which asks the operating system for the current
    working directory of this process.

    Example usage:
        pysh /home/student $ pwd
        /home/student
    """
    print(os.getcwd())


# ---------------------------------------------------------------------------
# Example built-in: exit
# ---------------------------------------------------------------------------


def builtin_exit(args):
    """
    Exit the shell.

    Raises SystemExit which is caught by the main loop in shell.py
    to break out of the loop cleanly.
    """
    sys.exit(0)

def builtin_cd(args):
    os.chdir(args[0])


# ---------------------------------------------------------------------------
# TODO: Implement the remaining built-in commands below.
#       Each function receives a list of string arguments.
#       Look at builtin_pwd above as an example to follow.
# ---------------------------------------------------------------------------

# Echo command
def builtin_echo(args):
    print(" ".join(args))

# help command
def builtin_help(args):
    print("Built-in commands:")
    print("  pwd              - print current working directory")
    print("  cd <path>        - change current working directory")
    print("  echo <text>      - print text to the terminal")
    print("  help             - show this help message")
    print("  exit             - exit the shell")
    print("  procinfo <pid>   - show info about a process")

# process info command
def builtin_procinfo(args):
    if not args:
        print("procinfo: missing pid")
        return
    try:
        pid = int(args[0])
        p = psutil.Process(pid)
        mem = p.memory_info()
        cpu = p.cpu_times()
        print(f"PID:         {pid}")
        print(f"Name:        {p.name()}")
        print(f"Status:      {p.status()}")
        print(f"Parent PID:  {p.ppid()}")
        print(f"Memory RSS:  {mem.rss / 1024 / 1024:.2f} MB")
        print(f"CPU user:    {cpu.user:.2f}s")
        print(f"CPU system:  {cpu.system:.2f}s")
    except ValueError:
        print(f"procinfo: '{args[0]}' is not a valid PID")
    except psutil.NoSuchProcess:
        print(f"procinfo: no process with PID {args[0]}")
    except psutil.AccessDenied:
        print(f"procinfo: access denied for PID {args[0]}")

# cat command
def builtin_cat(args):
    if not args:
        print("cat: missing file operand")
        return
    for filename in args:
        try:
            with open(filename, "r") as f:
                print(f.read(), end="")
        except FileNotFoundError:
            print(f"cat: {filename}: No such file or directory")
        except PermissionError:
            print(f"cat: {filename}: Permission denied")

# head command
def builtin_head(args):
    if not args:
        print("head: missing file operand")
        return
    n = 10
    filenames = args
    if args[0] == "-n":
        n = int(args[1])
        filenames = args[2:]
    for filename in filenames:
        try:
            with open(filename, "r") as f:
                lines = f.readlines()
            print("".join(lines[:n]), end="")
        except FileNotFoundError:
            print(f"head: {filename}: No such file or directory")
        except PermissionError:
            print(f"head: {filename}: Permission denied")


def builtin_wc(args):
    if not args:
        print("wc: missing file operand")
        return
    total_lines, total_words, total_chars = 0, 0, 0
    for filename in args:
        try:
            with open(filename, "r") as f:
                content = f.read()
            lines = content.splitlines()
            words = content.split()
            chars = len(content)
            total_lines += len(lines)
            total_words += len(words)
            total_chars += chars
            print(f"{len(lines):>8} {len(words):>8} {chars:>8} {filename}")
        except FileNotFoundError:
            print(f"wc: {filename}: No such file or directory")
        except PermissionError:
            print(f"wc: {filename}: Permission denied")
    if len(args) > 1:
        print(f"{total_lines:>8} {total_words:>8} {total_chars:>8} total")
