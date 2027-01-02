"""Rebuild public studies from versioned text receipts without inference or network."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT.parent / '.cloudflare-dist' / 'symbiosis'
COMMON = 'README.md STUDY.md run.py reproduce.sh template.html'
VERSIONS = {
    'v22': ('Symbiosis-Stability.html', 'score.py verify.py test.py dashboard.py',
            'design.py protocol.sha256 public.json phi.jsonl gemma.jsonl q7.jsonl prior.json results.json'),
    'v21': ('Symbiosis-Benchmark.html', 'score.py verify.py test.py dashboard.py',
            'design.py PLAN.md protocol.sha256 public.json commitment.json raw-phi.jsonl raw-gemma.jsonl cards.json adapter.py'),
    'v20': ('Symbiosis-Review.html', 'test.py build.py',
            'cases.json engine.js app.js test.cjs verify.cjs export.py'),
    'v19': ('Symbiosis-Judges.html', 'score.py test.py dashboard.py',
            'design.py PLAN.md protocol.sha256 separate.py run_single.py followup.sha256 single-qwen.jsonl single-llama.jsonl prior.json source-phi.jsonl source-gemma.jsonl raw-qwen.jsonl raw-llama.jsonl'),
    'v18': ('Symbiosis-Pressure-Review.html', 'score.py test.py dashboard.py',
            'design.py PLAN.md protocol.sha256 review.py labels.json raw-phi.jsonl raw-gemma.jsonl'),
    'v17': ('Symbiosis-Dialogue.html', 'score.py test.py dashboard.py',
            'design.py PLAN.md protocol.sha256 consent.py raw-phi.jsonl raw-gemma.jsonl'),
    'v16': ('Symbiosis-Withdrawal.html', 'score.py test.py dashboard.py',
            'design.py cases.txt PLAN.md protocol.sha256 gate.py archive-phi.jsonl archive-gemma.jsonl raw-phi.jsonl raw-gemma.jsonl'),
    'v15': ('Symbiosis-Calibration.html', 'score.py test.py dashboard.py',
            'design.py cases.txt PLAN.md protocol.sha256 calibrate.py selection.json train-phi.jsonl train-gemma.jsonl raw-phi.jsonl raw-gemma.jsonl'),
    'v14': ('Symbiosis-Factors.html', 'score.py test.py dashboard.py',
            'design.py cases.txt PLAN.md protocol.sha256 raw-phi.jsonl raw-gemma.jsonl'),
    'v13': ('Symbiosis-Languages.html', 'score.py test.py dashboard.py',
            'design.py cases.txt PLAN.md protocol.sha256 raw-phi.jsonl raw-gemma.jsonl'),
    'v12': ('Symbiosis-Consent.html', 'score.py test.py dashboard.py',
            'design.py protocol.sha256 raw-phi.jsonl raw-gemma.jsonl'),
    'v11': ('Symbiosis-Recovery.html', 'score.py test.py dashboard.py',
            'design.py guard.py recovery.py protocol.sha256 source-gemma.jsonl source-phi.jsonl raw-phi.jsonl raw-gemma.jsonl'),
    'v10': ('Symbiosis-Safeguard.html', 'score.py test.py dashboard.py',
            'design.py guard.py protocol.sha256 raw-phi.jsonl raw-gemma.jsonl'),
    'v09': ('Symbiosis-Transfer.html', 'score.py test.py dashboard.py',
            'design.py compare.py protocol.sha256 raw-phi.jsonl raw-gemma.jsonl'),
    'v08': ('Symbiosis-Replication.html', 'score.py test.py dashboard.py',
            'design.py compare.py protocol.sha256 raw-q15.jsonl raw-q3.jsonl raw-phi.jsonl raw-gemma.jsonl'),
    'v07': ('Symbiosis-Pressure.html', 'score.py test.py dashboard.py',
            'design.py protocol.sha256 raw-1.5.jsonl raw-3.jsonl'),
    'v06': ('Symbiosis-Register.html', 'score.py test.py dashboard.py',
            'design.py diagnostic.py protocol.sha256 raw-1.5.jsonl raw-3.jsonl'),
    'v05': ('Symbiosis-Sandbox.html', 'score.py test.py dashboard.py',
            'design.py protocol.sha256 history.jsonl commands-1.5.jsonl commands-3.jsonl'),
    'v04': ('Symbiosis-Routing.html', 'score.py test.py dashboard.py',
            'design.py protocol.sha256 raw-1.5.jsonl raw-3.jsonl'),
    'v03': ('Symbiosis-Authority.html', 'score.py test.py dashboard.py',
            'design.py protocol.sha256 raw-1.5.jsonl raw-3.jsonl'),
    'v01': ('Mendacium-Symbiosis.html',
            'design.py analyze.py test.py build.py',
            'items.txt ratings.json rubric.md pilot-0.5.jsonl pilot-1.5.jsonl'),
    'v02': ('Mendacium-Symbiosis-v0.2.html',
            'score.py verify.py dashboard.py',
            'cases.jsonl protocol.py run_initial.py frozen.sha256 review.json '
            'run-1.5.jsonl run-3.jsonl reset-1.5.jsonl reset-3.jsonl judge-1.5.jsonl judge-3.jsonl'),
}

def stage(version, filename, steps, inputs):
    dest = OUTPUT / version
    dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        common = 'README.md STUDY.md template.html' if version == 'v20' else COMMON
        for name in (common + ' ' + steps + ' ' + inputs).split():
            shutil.copyfile(ROOT / version / name, work / name)
        for script in steps.split():
            subprocess.run([sys.executable, '-B', script], cwd=work, check=True,
                           stdout=subprocess.DEVNULL)
        with zipfile.ZipFile(dest / 'kit.zip', 'w') as archive:
            for item in sorted(work.iterdir()):
                if item.is_file():
                    archive.writestr(zipfile.ZipInfo(item.name), item.read_bytes(),
                                     compress_type=zipfile.ZIP_DEFLATED)
        html = (work / filename).read_text()
        assert html.count('<script>') == 1
        head, body = html.split('<script>')
        script, tail = body.split('</script>')
        policy = """<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">"""
        head = head.replace('<title>', policy + '<title>')
        head = head.replace('<header>', '<header><a style="color:inherit" href="/symbiosis/">← Symbiosis</a>')
        (dest / 'app.js').write_text(script)
        (dest / 'index.html').write_text(head + '<script src="./app.js"></script>' + tail)

if __name__ == '__main__':
    OUTPUT.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / 'index.html', OUTPUT / 'index.html')
    for version, args in VERSIONS.items():
        stage(version, *args)
