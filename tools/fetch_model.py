#!/usr/bin/env python3
"""Get the weights of SuperPoint + LightGlue at the pinned revision, and check their SHA-256 values.

The weights are not in this repository. This tool downloads three files (55 MB in all) from Hugging Face:
  repository ETH-CVG/lightglue_superpoint, revision 5f5f626efee99f37dbc9eafea879d24d297aeab8.
A revision names one saved state of the files, so a later change on Hugging Face does not change what this tool
gets. huggingface_hub keeps the download in models/.hf_cache/ (and its other files in models/.hf_home/, unless
HF_HOME is set); the tool then puts the three files in
models/lightglue_superpoint/ (as hard links, so they take no more disk; as copies where links are not possible).
The .gitignore excludes models/. Then the tool compares the SHA-256 of each file with the value in
tools/common.py (MODEL_FILES).

  python3 tools/fetch_model.py                  # download, then check
  python3 tools/fetch_model.py --check          # check an existing download; no network
  python3 tools/fetch_model.py --from-dir DIR   # take the three files from a folder that holds them, then check
  python3 tools/fetch_model.py --cache-dir DIR  # use an existing huggingface_hub cache folder (a "hub" folder)

The license of the weights is not the license of this repository: the tool prints it. Read it before you
download.
"""
import argparse
import os
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C   # noqa: E402


def check(dest):
    rows = C.check_model_files(dest)
    ok_all = True
    for name, nbytes, sha, ok in rows:
        want_bytes, want_sha = C.MODEL_FILES[name]
        if sha is None:
            C.say('  %-26s missing' % name)
        else:
            C.say('  %-26s %10d bytes  SHA-256 %s  %s' % (name, nbytes, sha, 'OK' if ok else 'DIFFERS'))
            if not ok:
                C.say('  %-26s %10d bytes  expected %s' % ('', want_bytes, want_sha))
        ok_all &= ok
    return ok_all


def place_files(src, dest):
    """Put the three files of folder src into dest: a hard link to the real file where possible, else a copy."""
    src = Path(src)
    dest.mkdir(parents=True, exist_ok=True)
    for name in C.MODEL_FILES:
        s = src / name
        if not s.exists():
            C.say('  %s: not in %s' % (name, C.rel(src)))
            continue
        real = s.resolve()              # in a huggingface_hub cache, the snapshot holds links to the stored files
        t = dest / name
        if t.exists() or t.is_symlink():
            t.unlink()
        try:
            os.link(real, t)
            how = 'linked'
        except OSError:
            shutil.copyfile(real, t)
            how = 'copied'
        C.say('  %s %s' % (how, name))


def download(dest, cache_dir):
    # huggingface_hub also writes outside its cache folder (its home folder, and the cache of its "xet" download
    # backend, both under ~/.cache/huggingface by default). Keep every write inside the repository, so that the tool
    # also runs where only the repository folder is writable (a sandbox, an AI agent). A value that you set wins.
    os.environ.setdefault('HF_HOME', str(C.ROOT / 'models' / '.hf_home'))
    try:
        from huggingface_hub import snapshot_download
    except ImportError:
        C.say('huggingface_hub is not installed: python3 -m pip install -r requirements.txt')
        return False
    C.say('downloading %s at revision %s (cache %s) ...' % (C.MODEL_REPO, C.MODEL_REVISION, C.rel(cache_dir)))
    t0 = time.time()
    try:
        snap = snapshot_download(repo_id=C.MODEL_REPO, revision=C.MODEL_REVISION,
                                 allow_patterns=list(C.MODEL_FILES), cache_dir=str(cache_dir))
    except Exception as e:   # report the reason and the way round it
        C.say('download failed: %s: %s' % (type(e).__name__, str(e).splitlines()[0] if str(e) else ''))
        C.say('If the message is about a file ("Operation not permitted", "Permission denied"), a folder is not '
              'writable: set HF_HOME to a writable folder. Else check the network (huggingface.co, and the download '
              'hosts that it names). Or download the three files by hand from %s/tree/%s and run '
              'python3 tools/fetch_model.py --from-dir <folder>' % (C.MODEL_URL, C.MODEL_REVISION))
        return False
    C.say('download done (%.1f s); the files are in the cache folder %s' % (time.time() - t0, C.rel(snap)))
    place_files(snap, dest)
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--check', action='store_true', help='only check an existing download (no network)')
    ap.add_argument('--from-dir', default=None, help='take the three files from this folder, then check')
    ap.add_argument('--dest', default=None, help='target folder (default: models/lightglue_superpoint)')
    ap.add_argument('--cache-dir', default=None, help='huggingface_hub cache folder (default: models/.hf_cache)')
    a = ap.parse_args()
    dest = Path(a.dest) if a.dest else C.MODEL_DIR
    cache_dir = Path(a.cache_dir) if a.cache_dir else C.MODEL_CACHE
    C.say('weights: %s, revision %s' % (C.MODEL_REPO, C.MODEL_REVISION))
    C.say(C.MODEL_LICENSE_NOTE)
    C.say('')
    if a.check:
        pass
    elif a.from_dir:
        place_files(Path(a.from_dir), dest)
    else:
        if all(ok for *_, ok in C.check_model_files(dest)):
            C.say('the files in %s already have the expected SHA-256 values: no download' % C.rel(dest))
        elif not download(dest, cache_dir):
            C.say('FAIL: download')
            return 1
    C.say('check of %s:' % C.rel(dest))
    ok = check(dest)
    v = C.versions()
    C.say('versions: Python %s, huggingface_hub %s, transformers %s, torch %s' % (
        v['python'], v['huggingface_hub'], v['transformers'], v['torch']))
    if not ok:
        C.say('Do not use these files. Delete %s and run python3 tools/fetch_model.py again. If the SHA-256 still '
              'differs, please report it (CONTRIBUTING.md).' % C.rel(dest))
    C.say('PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
