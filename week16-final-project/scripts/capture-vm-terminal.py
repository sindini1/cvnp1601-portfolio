#!/usr/bin/env python3
"""Capture a real X11 terminal on the cloud lab VM; no text is drawn onto images.

The shell prompt expands Bash's actual username and hostname. Privileged deployment
is performed by the CI administrator; this ordinary account views its saved output
and independently runs unprivileged inventory, syntax, identity, and HTTP checks.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import pwd
import socket
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'screenshots'
HOME = Path.home()
COLS, ROWS = 122, 46


def session(spec_path, ready_path):
    import pexpect

    spec = json.loads(Path(spec_path).read_text())
    ready = Path(ready_path)
    class TerminalOutput:
        def write(self, value):
            os.write(1, value)
        def flush(self):
            pass
    try:
        env = dict(os.environ, TERM='xterm-256color')
        child = pexpect.spawn('/bin/bash', ['--noprofile', '--rcfile', spec['rc'], '-i'],
                              cwd=str(HOME), env=env, dimensions=(ROWS, COLS), timeout=120)
        child.logfile_read = TerminalOutput()
        prompt_end = b'\x1b[00m$ '
        child.expect_exact(prompt_end)
        child.sendline(b'clear')
        child.expect_exact(prompt_end)
        child.sendline(spec['command'].encode())
        child.expect_exact(prompt_end)
        code = int(Path(spec['status']).read_text().strip())
        ready.write_text(json.dumps({'exit_status': code}))
        # Keep this real shell on screen until the parent has captured the display.
        while True:
            time.sleep(0.2)
    except Exception as exc:
        ready.write_text(json.dumps({'error': str(exc)}))
        raise


def run():
    from PIL import Image

    os.chdir(ROOT)
    user = pwd.getpwuid(os.getuid()).pw_name
    host = socket.gethostname()
    assert user == 'sindini' and os.getuid() != 0, 'Capture must run as the ordinary sindini account'
    assert host == 'cvnp1601-lab', 'Configure the actual VM hostname before capture'
    assert Path('/proc/1/comm').read_text().strip() == 'systemd', 'Use the actual systemd VM host'
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob('*.png'):
        old.unlink()
    (OUT / 'manifest.json').unlink(missing_ok=True)
    identity = subprocess.check_output(
        ['bash', '-c', 'id; hostname; uname -sr; systemd-detect-virt --vm; cat /proc/sys/kernel/random/boot_id'],
        text=True)
    (ROOT / 'reports/vm_identity.txt').write_text(
        f'Hostname: {host}\nUser: {user}\nUTC: {dt.datetime.now(dt.timezone.utc).isoformat()}\n{identity}')

    # The identity image exists before the report's repository tree is generated.
    specs = [
        ('vm-identity.png', 0, 'Actual VM and account identity', 'reports/vm_identity.txt',
         'whoami; hostname; uname -s; systemctl is-active docker; systemctl is-enabled docker'),
        ('task01-structure.png', 1, 'Initial repository structure', 'reports/initial_structure.txt',
         'cat "$project/reports/initial_structure.txt"'),
        ('task01-first-commit.png', 1, 'First structure commit', 'reports/initial_commit.txt',
         'cat "$project/reports/initial_commit.txt"'),
        ('task02-inventory.png', 2, 'Scoped inventory', 'reports/inventory.txt',
         'ansible-inventory -i "$project/inventory.ini" --list'),
        ('task02-ping.png', 2, 'Live Ansible ping', 'reports/ping.txt',
         'ansible web -i "$project/inventory.ini" -m ping'),
        ('task02-playbook.png', 2, 'Scoped play and enabled Docker service', 'site.yml',
         'sed -n "1,24p;42,60p" "$project/site.yml"'),
        ('task02-container-tasks.png', 2, 'Container task excerpt', 'site.yml',
         'sed -n "130,165p" "$project/site.yml"'),
        ('task02-settings.png', 2, 'Explicit deployment settings', 'vars.yml',
         'cat "$project/vars.yml"'),
        ('task02-syntax-check.png', 2, 'Live syntax check', 'reports/syntax_check.txt',
         'ansible-playbook -i "$project/inventory.ini" "$project/site.yml" --syntax-check'),
        ('task02-check-mode.png', 2, 'Saved check-mode result', 'reports/check_mode.txt',
         'tail -n 35 "$project/reports/check_mode.txt"'),
        ('task03-first-run.png', 3, 'First deployment recap', 'reports/final_first_run.txt',
         'tail -n 34 "$project/reports/final_first_run.txt"'),
        ('task03-second-run.png', 3, 'Second deployment recap', 'reports/final_second_run.txt',
         'tail -n 34 "$project/reports/final_second_run.txt"'),
        ('task03-container.png', 3, 'Saved running container state', 'reports/docker_ps.txt',
         'cat "$project/reports/docker_ps.txt"'),
        ('task03-logs.png', 3, 'Saved timestamped container logs', 'reports/docker_logs.txt',
         'cat "$project/reports/docker_logs.txt"'),
        ('task03-inspect.png', 3, 'Selected actual Docker inspect fields', 'reports/docker_inspect.json',
         'jq -c ".[0] | {Name, User:.Config.User, Running:.State.Running, Health:.State.Health.Status, Ports:.HostConfig.PortBindings, Restart:.HostConfig.RestartPolicy, Mounts:[.Mounts[]|{Type,Name,Destination,RW}]}" "$project/reports/docker_inspect.json"'),
        ('task03-volume.png', 3, 'Saved named-volume inspection', 'reports/volume.txt',
         'cat "$project/reports/volume.txt"'),
        ('task03-curl.png', 3, 'Live host HTTP verification', 'reports/curl.txt',
         'curl --fail --show-error -I http://127.0.0.1:8080/'),
        ('task03-permissions.png', 3, 'Saved managed-file permissions', 'reports/permissions.txt',
         'cat "$project/reports/permissions.txt"'),
        ('task04-readme.png', 4, 'README portfolio card and AI statement', 'README.md',
         'sed -n "10,31p" "$project/README.md"'),
        ('task04-rollback.png', 4, 'Rollback instructions', 'README.md',
         'awk "/^## Rollback and restoration/{show=1} /^## Reboot verification/{show=0} show" "$project/README.md"'),
        ('task05-git-history.png', 5, 'Recorded Git history', 'reports/git_history.txt',
         'cat "$project/reports/git_history.txt"'),
        ('task06-daemon-restart.png', 6, 'Saved daemon restart verification', 'reports/daemon_restart.txt',
         'cat "$project/reports/daemon_restart.txt"'),
        ('task05-final-report.png', 5, 'Final report and production standards', 'final-evidence-report.md',
         'head -n 35 "$project/final-evidence-report.md"'),
    ]
    manifest = {'kind': 'native-terminal-captures', 'complete': False, 'hostname': host,
                'user': user, 'source_commit': commit,
                'environment': 'Fresh GitHub-hosted Ubuntu 24.04 VM', 'images': []}
    display = ':99'
    with tempfile.TemporaryDirectory(prefix='week16-terminal-') as temp:
        temp = Path(temp)
        rc = temp / 'bashrc'
        status = temp / 'status'
        rc.write_text(
            'export project=' + repr(str(ROOT)) + '\n'
            'export ANSIBLE_CONFIG="$project/ansible.cfg"\n'
            'export ANSIBLE_NOCOLOR=1\n'
            'HISTFILE=/dev/null\n'
            'PS1="\\[\\e[01;32m\\]\\u@\\h\\[\\e[00m\\]:\\[\\e[01;34m\\]\\w\\[\\e[00m\\]\\$ "\n'
            + 'PROMPT_COMMAND=\'__result=$?; printf "%s\\n" "$__result" > ' + str(status) + "'\n")
        xvfb_log = (temp / 'xvfb.log').open('wb')
        server = subprocess.Popen(['Xvfb', display, '-screen', '0', '1113x900x24', '-nolisten', 'tcp'],
                                  stdout=xvfb_log, stderr=subprocess.STDOUT)
        env = dict(os.environ, DISPLAY=display)
        try:
            for _ in range(100):
                if subprocess.run(['xdpyinfo'], env=env, stdout=subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL).returncode == 0:
                    break
                if server.poll() is not None:
                    raise RuntimeError('Xvfb failed: ' + (temp / 'xvfb.log').read_text())
                time.sleep(0.1)
            else:
                raise RuntimeError('X11 display did not become ready')

            # Capture the report again after all image paths exist, keeping its tree accurate.
            for index, (name, task, title, source, command) in enumerate(specs + [specs[-1]]):
                if index in (1, len(specs)):
                    subprocess.run([sys.executable, str(ROOT / 'scripts/render-report.py')], check=True)
                spec = temp / 'session.json'
                ready = temp / 'ready.json'
                ready.unlink(missing_ok=True)
                spec.write_text(json.dumps({'command': command, 'rc': str(rc), 'status': str(status)}))
                with (temp / 'xterm.log').open('wb') as log:
                    term = subprocess.Popen(
                        ['xterm', '-display', display, '-geometry', f'{COLS}x{ROWS}+0+0',
                         '-fa', 'Liberation Mono', '-fs', '11', '-bg', '#0c0c0c', '-fg', '#cccccc',
                         '-xrm', 'XTerm*color2: #4e9a06', '-xrm', 'XTerm*color10: #4e9a06',
                         '-xrm', 'XTerm*color4: #3465a4', '-xrm', 'XTerm*color12: #3465a4',
                         '-b', '2', '-bw', '0', '+sb', '-u8', '-title', name,
                         '-e', sys.executable, str(Path(__file__).resolve()),
                         '--session', str(spec), '--ready', str(ready)],
                        env=env, stdout=log, stderr=subprocess.STDOUT)
                    try:
                        deadline = time.monotonic() + 150
                        while not ready.exists():
                            if term.poll() is not None:
                                raise RuntimeError('Terminal exited: ' + (temp / 'xterm.log').read_text())
                            if time.monotonic() > deadline:
                                raise RuntimeError('Terminal command timed out: ' + command)
                            time.sleep(0.1)
                        result = json.loads(ready.read_text())
                        if result.get('exit_status') != 0:
                            raise RuntimeError(f'Terminal command failed: {command}: {result}')
                        time.sleep(0.3)
                        image = OUT / name
                        subprocess.run(['import', '-display', display, '-window', 'root', str(image)], check=True)
                        with Image.open(image) as frame:
                            assert frame.size == (1113, 900)
                            green = sum(1 for r, g, b in frame.convert('RGB').getdata()
                                        if g > 100 and g > r * 1.4 and g > b * 1.2)
                            assert green > 30, 'The actual colored shell prompt is missing'
                        view = {
                            'file': name, 'task': task, 'title': title, 'source': source,
                            'command': command, 'exit_status': result['exit_status'],
                            'hostname': host, 'user': user,
                            'captured_at': dt.datetime.now(dt.timezone.utc).isoformat(),
                            'source_sha256': hashlib.sha256((ROOT / source).read_bytes()).hexdigest(),
                            'image_sha256': hashlib.sha256(image.read_bytes()).hexdigest(),
                        }
                        if index < len(specs):
                            manifest['images'].append(view)
                        else:
                            manifest['images'][-1] = view
                        (OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
                        print('Captured actual VM terminal:', name, flush=True)
                    finally:
                        term.terminate()
                        try:
                            term.wait(timeout=5)
                        except subprocess.TimeoutExpired:
                            term.kill()
                            term.wait()
            manifest['complete'] = True
            (OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
        finally:
            server.terminate()
            server.wait(timeout=5)
            xvfb_log.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--session')
    parser.add_argument('--ready')
    args = parser.parse_args()
    if args.session:
        session(args.session, args.ready)
    else:
        run()
