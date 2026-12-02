"""Multi-runner: jalankan .js .jsx .tsx .py .php lewat satu perintah `ec`."""
import os
import shutil
import subprocess
import sys

# Urutan kandidat: yang pertama ditemukan di sistem akan dipakai.
RUNNERS = {
    ".js":  [["bun", "run"], ["node"]],
    ".jsx": [["bun", "run"], ["npx", "tsx"]],
    ".tsx": [["bun", "run"], ["npx", "tsx"]],
    ".py":  [[sys.executable], ["python3"], ["python"]],
    ".php": [["php"]],
}

INSTALL_HINT = {
    ".js":  "Install Bun (https://bun.sh) atau Node.js (https://nodejs.org).",
    ".jsx": "Install Bun (https://bun.sh) atau Node.js + tsx (npx tsx).",
    ".tsx": "Install Bun (https://bun.sh) atau Node.js + tsx (npx tsx).",
    ".py":  "Install Python (https://python.org).",
    ".php": "Install PHP (https://php.net).",
}


def supported_extensions():
    return sorted(RUNNERS)


def _available(cmd):
    exe = cmd[0]
    return bool(shutil.which(exe) or (os.path.isabs(exe) and os.path.isfile(exe)))


def run_external(path, args=None):
    """Jalankan file non-ec dengan runtime yang sesuai. Mengembalikan exit code."""
    ext = os.path.splitext(path)[1].lower()
    if not os.path.isfile(path):
        print("File tidak ditemukan / File not found: %s" % path, file=sys.stderr)
        return 1
    for cmd in RUNNERS[ext]:
        if _available(cmd):
            try:
                return subprocess.run([*cmd, path, *(args or [])]).returncode
            except KeyboardInterrupt:
                return 130
    print("Runtime untuk %s tidak ditemukan / runtime for %s not found." % (ext, ext),
          file=sys.stderr)
    print(INSTALL_HINT[ext], file=sys.stderr)
    return 127
