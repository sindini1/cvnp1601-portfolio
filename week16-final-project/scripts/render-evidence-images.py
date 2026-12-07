#!/usr/bin/env python3
"""Make labeled dark evidence views from saved files; never invent terminal output.

Optional dependency: Pillow. The original text reports remain the source of truth.
"""
import json
import hashlib
from pathlib import Path
import textwrap

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'screenshots'
OUT.mkdir(exist_ok=True)
font_paths = [
    '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',
    '/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf',
]
font_path = next((p for p in font_paths if Path(p).exists()), None)
FONT = ImageFont.truetype(font_path, 19) if font_path else ImageFont.load_default(size=19)
TITLE = ImageFont.truetype(font_path, 25) if font_path else ImageFont.load_default(size=25)
SMALL = ImageFont.truetype(font_path, 16) if font_path else ImageFont.load_default(size=16)
WIDTH, PAD, LINE = 1440, 30, 28
views = []


def content(source):
    return (ROOT / source).read_text(errors='replace')


def draw_view(name, task, title, source, text=None, selection='Complete source file'):
    value = content(source) if text is None else text
    lines = []
    for line in value.expandtabs(4).splitlines():
        lines.extend(textwrap.wrap(line, width=116, replace_whitespace=False,
                                   drop_whitespace=False) or [''])
    height = 172 + LINE * len(lines)
    im = Image.new('RGB', (WIDTH, height), '#101010')
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 0, WIDTH, 120), fill='#1c1c1c')
    draw.text((PAD, 16), title, font=TITLE, fill='#8ae234')
    draw.text((PAD, 54), f'Source: {source}', font=SMALL, fill='#c6c6c6')
    draw.text((PAD, 83), f'Rendered evidence view | {selection}', font=SMALL, fill='#929292')
    y = 137
    for line in lines:
        color = '#d7d7d7'
        if line.startswith(('Hostname:', 'UTC:', 'Command:', 'PLAY ', 'TASK ', '##', '# ')):
            color = '#8ae234'
        elif line.startswith(('ok:', 'changed:', 'localhost ', 'PASS:', 'HTTP/', 'Exit status: 0')):
            color = '#b8ed92'
        elif line.startswith('... ['):
            color = '#929292'
        draw.text((PAD, y), line, font=FONT, fill=color)
        y += LINE
    # Indexed PNG keeps the evidence text readable and the files small.
    im.quantize(colors=128).save(OUT / name, optimize=True)
    views.append(dict(file=name, task=task, title=title, source=source, selection=selection,
                      source_sha256=hashlib.sha256((ROOT / source).read_bytes()).hexdigest()))


def recap(source):
    lines = content(source).splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith('TASK [Read the previous container'))
    return '\n'.join(lines[:4] + ['', '... [intermediate task detail omitted; complete output is in the source file] ...', ''] + lines[start:])


draw_view('task01-structure.png', 1, 'Task 1 | Initial repository structure', 'reports/initial_structure.txt')
draw_view('task01-first-commit.png', 1, 'Task 1 | Initial Git commit', 'reports/initial_commit.txt')
draw_view('task02-inventory.png', 2, 'Task 2 | Scoped Ansible inventory', 'reports/inventory.txt')
draw_view('task02-ping.png', 2, 'Task 2 | Ansible ping', 'reports/ping.txt')
draw_view('task02-playbook.png', 2, 'Task 2 | Playbook: prepare the host', 'site.yml',
          '\n'.join(content('site.yml').splitlines()[:75]), 'Source lines 1-75')
draw_view('task02-container-tasks.png', 2, 'Task 2 | Playbook: container settings', 'site.yml',
          '\n'.join(content('site.yml').splitlines()[129:172]), 'Source lines 130-172')
draw_view('task02-settings.png', 2, 'Task 2 | Explicit deployment values', 'vars.yml')
draw_view('task02-syntax-check.png', 2, 'Task 2 | Syntax check passed', 'reports/syntax_check.txt')
draw_view('task02-check-mode.png', 2, 'Task 2 | Check mode and its boundaries', 'reports/check_mode.txt')
draw_view('task03-first-run.png', 3, 'Task 3 | First deployment run', 'reports/final_first_run.txt',
          recap('reports/final_first_run.txt'), 'Recorded header, final tasks, and recap excerpt')
draw_view('task03-second-run.png', 3, 'Task 3 | Second run: changed=0', 'reports/final_second_run.txt',
          recap('reports/final_second_run.txt'), 'Recorded header, final tasks, and recap excerpt')
draw_view('task03-container.png', 3, 'Task 3 | Running container and published port', 'reports/docker_ps.txt')
draw_view('task03-logs.png', 3, 'Task 3 | Timestamped container logs', 'reports/docker_logs.txt')
c = json.loads(content('reports/docker_inspect.json'))[0]
selected = {key:c[key] for key in ('Name', 'Image', 'State', 'Mounts')}
selected['Config'] = {key:c['Config'][key] for key in ('Image', 'User')}
selected['HostConfig'] = {key:c['HostConfig'][key] for key in
                          ('PortBindings', 'RestartPolicy', 'ReadonlyRootfs', 'CapDrop', 'SecurityOpt')}
draw_view('task03-inspect.png', 3, 'Task 3 | Docker inspection', 'reports/docker_inspect.json',
          json.dumps(selected, indent=2), 'Selected fields from the recorded inspection JSON')
draw_view('task03-volume.png', 3, 'Task 3 | Named persistent volume', 'reports/volume.txt')
draw_view('task03-curl.png', 3, 'Task 3 | Host HTTP verification: 200 OK', 'reports/curl.txt')
draw_view('task03-permissions.png', 3, 'Task 3 | File permission verification', 'reports/permissions.txt')
readme = content('README.md')
draw_view('task04-readme.png', 4, 'Task 4 | README and AI tool use statement', 'README.md',
          readme.split('## Prerequisites and scope')[0], 'README opening sections')
rollback = '## Rollback and restoration' + readme.split('## Rollback and restoration', 1)[1].split('## Reboot verification', 1)[0]
draw_view('task04-rollback.png', 4, 'Task 4 | Evidence before rollback; retain the volume', 'README.md',
          rollback, 'Rollback and restoration section')
draw_view('task05-git-history.png', 5, 'Task 5 | Meaningful Git history', 'reports/git_history.txt')
report = content('final-evidence-report.md')
draw_view('task05-final-report.png', 5, 'Task 5 | Report header and production standards', 'final-evidence-report.md',
          report.split('## Repository tree')[0], 'Header, execution scope, and all-six standards checklist')
draw_view('task06-daemon-restart.png', 6, 'Additional test | Recovery after Docker restart', 'reports/daemon_restart.txt')

rows = '\n'.join(f"| {v['task']} | [{v['title']}]({v['file']}) | [{v['source']}](../{v['source']}) | {v['selection']} |" for v in views)
capture_host = content('reports/environment.txt').splitlines()[0].removeprefix('Hostname: ')
capture_kind = 'GitHub Actions Ubuntu host' if '**Execution environment:** GitHub Actions' in report else 'deployment host'
index = f'''# Week 16 — Dark Evidence Views

I included these dark transcript views so the deployment evidence is easy to read.
They are rendered from the saved reports and source files. Each image identifies
its source and labels any excerpt or
selected JSON fields. The original text reports retain the complete command output.
These are transcript images; original terminal screenshots are a separate capture type.

The deployment reports were captured on the {capture_kind}
`{capture_host}`. My lab VM is `cvnp1601-lab`; these images keep the actual test-host
identity. Original VM terminal screenshots can be added after running the project there.

| Task | Evidence image | Original source | View |
| --- | --- | --- | --- |
{rows}

## Regenerate from a new real run

After collecting fresh reports on the deployment host, install the optional
image-rendering dependency and recreate these views:

```bash
python -m pip install Pillow
python3 scripts/render-evidence-images.py
```

This does not execute a deployment or change the saved logs. The view for Task 6
shows the additional daemon restart test; the required four-part reboot diagnosis
is in [week16-diagnosis.md](../week16-diagnosis.md).
'''
(OUT / 'README.md').write_text(index)
(OUT / 'manifest.json').write_text(json.dumps(views, indent=2) + '\n')
for item in views:
    p = OUT / item['file']
    print(f'{p.name}: {p.stat().st_size} bytes')
