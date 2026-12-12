"""Download public, pinned qBit Manage evidence without running upstream code.

Requires curl with a working system certificate store. No private files are uploaded.
"""
import hashlib
import json
import os
import re
import subprocess
import tarfile
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'data/private/preparation/CVE-2025-55295/evidence'
REPO = 'StuffAnThings/qbit_manage'


def main():
    os.umask(0o077)
    DEST.mkdir(parents=True, exist_ok=True, mode=0o700)
    manifest_path = DEST / 'manifest.json'
    if manifest_path.exists():
        raise SystemExit('Evidence already exists. Keep this packet frozen; use a separate revision for recollection.')
    records = []

    def fetch(url, name):
        target = DEST / name
        if target.exists():
            raise ValueError(f'Refusing to overwrite {target}')
        with tempfile.NamedTemporaryFile(dir=DEST, delete=False) as tmp:
            temporary = Path(tmp.name)
        try:
            subprocess.run(['curl', '--fail', '--silent', '--show-error', '--location',
                            '--proto', '=https', '--proto-redir', '=https', '--max-time', '60',
                            '--output', str(temporary), url], check=True)
            content = temporary.read_bytes()
            temporary.replace(target)
        finally:
            temporary.unlink(missing_ok=True)
        target.chmod(0o600)
        records.append(dict(path=name, url=url, retrieved_utc=datetime.now(timezone.utc).isoformat(),
                            sha256=hashlib.sha256(content).hexdigest(), bytes=len(content)))
        return content

    pins = []
    for version in ('v4.5.3', 'v4.5.4'):
        ref = json.loads(fetch(f'https://api.github.com/repos/{REPO}/git/ref/tags/{version}', f'{version}-ref.json'))
        obj = ref['object']
        while obj['type'] == 'tag':
            ref = json.loads(fetch(f'https://api.github.com/repos/{REPO}/git/tags/{obj["sha"]}', f'{obj["sha"]}-tag.json'))
            obj = ref['object']
        sha = obj['sha']
        if obj['type'] != 'commit' or not re.fullmatch('[a-f0-9]{40}', sha):
            raise ValueError('Tag does not resolve to an exact commit')
        archive_name = f'{version}-{sha}.tar.gz'
        fetch(f'https://codeload.github.com/{REPO}/tar.gz/{sha}', archive_name)
        pins.append(dict(version=version, commit=sha, archive=archive_name))
        # Extract only relevant plain files for inspection. Never execute or install them.
        with tarfile.open(DEST / archive_name, 'r:gz') as archive:
            for member in archive.getmembers():
                if not member.isfile() or member.size > 2_000_000:
                    continue
                rel = '/'.join(member.name.split('/')[1:])
                if not rel.endswith('.py'):
                    continue
                content = archive.extractfile(member).read()
                if b'def restore_config_from_backup' not in content:
                    continue
                name = f'{version}-restore-source.py.txt'
                if (DEST / name).exists():
                    raise ValueError('Multiple restore implementations require manual selection')
                (DEST / name).write_bytes(content)
                records.append(dict(path=name, url=f'https://github.com/{REPO}/blob/{sha}/{rel}',
                                    archive_member=member.name, sha256=hashlib.sha256(content).hexdigest(),
                                    bytes=len(content), retrieved_utc=datetime.now(timezone.utc).isoformat()))
                pins[-1]['source_path'] = rel
        print(version, sha, pins[-1].get('source_path', 'restore implementation not located'), flush=True)
    fetch(f'https://api.github.com/repos/{REPO}/security-advisories/GHSA-vh56-26wq-vvfv', 'advisory.json')
    manifest_path.write_text(json.dumps(dict(cve_id='CVE-2025-55295', repository=f'https://github.com/{REPO}',
                                            pins=pins, files=records, execution='No upstream code was executed.'), indent=2)+'\n')
    manifest_path.chmod(0o600)
    print(f'Saved {len(records)} evidence files and a hash manifest.')


if __name__ == '__main__':
    main()
