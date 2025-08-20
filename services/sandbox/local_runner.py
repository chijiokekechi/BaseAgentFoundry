import subprocess, tempfile, os, textwrap, resource, signal, time

class ExecResult:
    def __init__(self, stdout: str, stderr: str, exit_code: int, time_ms: int):
        self.stdout = stdout
        self.stderr = stderr
        self.exit_code = exit_code
        self.time_ms = time_ms

class LocalSandboxRunner:
    def __init__(self, timeout_s: int = 15, allow_network: bool = False):
        self.timeout_s = timeout_s
        self.allow_network = allow_network  # not used; assume no network in this runner

    def run(self, lang: str, code: str, stdin: str = "") -> ExecResult:
        work = tempfile.mkdtemp(prefix="code-")
        try:
            cmd = []
            if lang == "python":
                fname = os.path.join(work, "main.py")
                with open(fname, "w", encoding="utf-8") as f:
                    f.write(code)
                cmd = ["python", fname]
            elif lang == "bash":
                fname = os.path.join(work, "run.sh")
                with open(fname, "w", encoding="utf-8") as f:
                    f.write(code)
                os.chmod(fname, 0o755)
                cmd = [fname]
            else:
                return ExecResult("", f"Unsupported language: {lang}", 2, 0)

            def preexec():
                # CPU/mem limits (very conservative)
                resource.setrlimit(resource.RLIMIT_CPU, (self.timeout_s, self.timeout_s))
                resource.setrlimit(resource.RLIMIT_AS, (512 * 1024 * 1024, 512 * 1024 * 1024))

            start = time.time()
            p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, preexec_fn=preexec, cwd=work, text=True)
            try:
                stdout, stderr = p.communicate(input=stdin, timeout=self.timeout_s)
            except subprocess.TimeoutExpired:
                p.kill()
                return ExecResult("", "Timeout", 124, int((time.time()-start)*1000))
            end = time.time()
            return ExecResult(stdout, stderr, p.returncode, int((end-start)*1000))
        finally:
            pass  # keep workspace ephemeral; could clean with shutil.rmtree
