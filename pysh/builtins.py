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
import time
import threading
import queue
import requests
import psutil
from pysh.colors import RED, GREEN, YELLOW, BLUE, RESET

# Shared state for download command
_dl_queue = queue.Queue()
_dl_lock = threading.Lock()
_dl_completed = 0
_dl_workers = []
_dl_total = 0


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
# Part 1 - Command Execution and Built-in Commands
# ---------------------------------------------------------------------------

# Echo command — test: echo hello world
def builtin_echo(args):
    print(" ".join(args))

# help command — test: help
def builtin_help(args):
    print("Built-in commands:")
    print("  pwd                        - print current working directory")
    print("  cd <path>                  - change current working directory")
    print("  echo <text>                - print text to the terminal")
    print("  help                       - show this help message")
    print("  exit                       - exit the shell")
    print("  procinfo <pid>             - show info about a process")
    print("  cat <file> [file2 ...]     - print contents of one or more files")
    print("  head [-n N] <file>         - print first N lines of a file (default 10)")
    print("  wc <file> [file2 ...]      - count lines, words, and characters in files")
    print("  sysinfo [--sort cpu|memory]- show live memory, CPU, and process info")
    print("  download <file> [-w N]     - download URLs from file using N workers (default 3)")
    print("  download --status          - show download queue and progress")

# process info command — test: procinfo 1
def builtin_procinfo(args):
    if not args:
        print("procinfo: missing pid")
        return
    try:
        # convert to pid to int
        pid = int(args[0]) 
        # assign process to p
        p = psutil.Process(pid)

        # grab memory and CPU usage from the OS 
        mem = p.memory_info()
        cpu = p.cpu_times()

        print(f"PID:         {pid}")
        print(f"Name:        {p.name()}")
        print(f"Status:      {p.status()}")
        print(f"Parent PID:  {p.ppid()}")
        # RSS is the actual physical memory the process is using
        print(f"Memory RSS:  {mem.rss / 1024 / 1024:.2f} MB")
        # user = time spent running the process, system = time spent on kernel calls
        print(f"CPU user:    {cpu.user:.2f}s")
        print(f"CPU system:  {cpu.system:.2f}s")
    except ValueError:
        print(f"procinfo: '{args[0]}' is not a valid PID")
    except psutil.NoSuchProcess:
        print(f"procinfo: no process with PID {args[0]}")
    except psutil.AccessDenied:
        print(f"procinfo: access denied for PID {args[0]}")

# ---------------------------------------------------------------------------
# Part 2 - File Utilities
# ---------------------------------------------------------------------------

# cat command — test: cat test_urls.txt
def builtin_cat(args):
    if not args:
        print("cat: missing file")
        return
    for filename in args:
        try:
            with open(filename, "r") as f:
                print(f.read(), end="")
        except FileNotFoundError:
            print(f"{RED}cat: {filename}: No such file or directory{RESET}")
        except PermissionError:
            print(f"{RED}cat: {filename}: Permission denied{RESET}")

# head command — test: head -n 3 test_urls.txt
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
            print(f"{RED}head: {filename}: No such file or directory{RESET}")
        except PermissionError:
            print(f"{RED}head: {filename}: Permission denied{RESET}")


# wc command — test: wc test_text.txt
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
            print(f"{RED}wc: {filename}: No such file or directory{RESET}")
        except PermissionError:
            print(f"{RED}wc: {filename}: Permission denied{RESET}")
    if len(args) > 1:
        print(f"{total_lines:>8} {total_words:>8} {total_chars:>8} total")


# ---------------------------------------------------------------------------
# Part 3 - Memory and System Monitoring
# ---------------------------------------------------------------------------

# sysinfo command — test: sysinfo or sysinfo --sort cpu
def builtin_sysinfo(args):
    sort_by = "memory"
    interval = 5

    if "--sort" in args:
        idx = args.index("--sort")
        if idx + 1 < len(args):
            sort_by = args[idx + 1]

    try:
        while True:
            mem = psutil.virtual_memory()
            swap = psutil.swap_memory()
            print(f"{BLUE}=== Memory ==={RESET}")
            print(f"Total:     {mem.total / 1024**3:.2f} GB")
            print(f"Used:      {mem.used / 1024**3:.2f} GB")
            print(f"Available: {mem.available / 1024**3:.2f} GB")
            print(f"Usage:     {YELLOW}{mem.percent}%{RESET}")
            print(f"Swap:      {swap.used / 1024**3:.2f} GB / {swap.total / 1024**3:.2f} GB ({swap.percent}%)")

            print()
            cpu_overall = psutil.cpu_percent(interval=0.1)
            cpu_cores = psutil.cpu_percent(interval=0.1, percpu=True)
            print(f"{BLUE}=== CPU ==={RESET}")
            print(f"Overall: {YELLOW}{cpu_overall}%{RESET}")
            for i, core in enumerate(cpu_cores):
                print(f"  Core {i}: {core}%")

            print()
            print(f"{BLUE}=== Top 10 Processes (sorted by {sort_by}) ==={RESET}")
            processes = []
            for p in psutil.process_iter(["pid", "name", "memory_percent", "cpu_percent"]):
                try:
                    processes.append(p.info)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass

            if sort_by == "cpu":
                processes.sort(key=lambda x: x["cpu_percent"] or 0, reverse=True)
            else:
                processes.sort(key=lambda x: x["memory_percent"] or 0, reverse=True)

            print(f"{'PID':>8} {'NAME':<20} {'MEM%':>6} {'CPU%':>6}")
            for p in processes[:10]:
                print(f"{p['pid']:>8} {p['name']:<20} {p['memory_percent']:>6.2f} {p['cpu_percent']:>6.2f}")

            print(f"\nRefreshing every {interval}s — Ctrl+C to exit")
            time.sleep(interval)
    except KeyboardInterrupt:
        print()


# Each worker runs in its own thread. It keeps grabbing URLs from the shared queue
# and downloading them one by one until the queue is empty, then it stops.
def _download_worker():
    global _dl_completed
    while True:
        try:
            url = _dl_queue.get(timeout=2)
        except queue.Empty:
            break
        try:
            filename = url.split("/")[-1]
            response = requests.get(url, timeout=30, stream=True)
            filepath = os.path.join("downloads", filename)
            with open(filepath, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            with _dl_lock:
                _dl_completed += 1
            print(f"\n[download] Done: {filename}")
        except Exception as e:
            print(f"\n[download] Error: {url} — {e}")
        finally:
            _dl_queue.task_done()


# ---------------------------------------------------------------------------
# Part 4 - Concurrency: Multi-threaded File Downloader
# ---------------------------------------------------------------------------

# download command — test: download test_urls.txt or download --status
def builtin_download(args):
    global _dl_completed, _dl_workers, _dl_total

    if not args:
        print("download: missing argument. Usage: download <file> [-w <workers>] or download --status")
        return

    if args[0] == "--status":
        active = sum(1 for w in _dl_workers if w.is_alive())
        print(f"Queued:    {_dl_queue.qsize()}")
        print(f"Workers:   {active} active")
        print(f"Completed: {_dl_completed} / {_dl_total}")
        return

    num_workers = 3
    filename = args[0]
    if "-w" in args:
        idx = args.index("-w")
        if idx + 1 < len(args):
            num_workers = int(args[idx + 1])

    try:
        with open(filename, "r") as f:
            urls = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print(f"download: {filename}: No such file or directory")
        return

    _dl_completed = 0
    _dl_workers.clear()
    _dl_total = len(urls)

    os.makedirs("downloads", exist_ok=True)

    for url in urls:
        _dl_queue.put(url)

    for _ in range(num_workers):
        t = threading.Thread(target=_download_worker, daemon=True)
        t.start()
        _dl_workers.append(t)

    print(f"[download] Started {num_workers} workers downloading {len(urls)} files to ./downloads/")
