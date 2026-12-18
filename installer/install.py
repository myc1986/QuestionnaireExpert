#!/usr/bin/env python3
"""Install a previously authenticated Expert portable ZIP package; never runs it."""
import argparse
import hashlib
import hmac
import os
import platform
import re
import shutil
import stat
import tempfile
import zipfile
from pathlib import Path

MAX_FILES = 20000
MAX_BYTES = 2 * 1024**3
RESERVED = {'CON', 'PRN', 'AUX', 'NUL', *(f'COM{i}' for i in range(1, 10)), *(f'LPT{i}' for i in range(1, 10))}


def current_rid():
    system = {'Windows': 'win', 'Darwin': 'osx', 'Linux': 'linux'}.get(platform.system())
    machine = platform.machine().lower()
    arch = {'amd64': 'x64', 'x86_64': 'x64', 'arm64': 'arm64', 'aarch64': 'arm64'}.get(machine)
    if system is None or arch is None:
        raise ValueError('Unsupported OS or architecture; use a native package.')
    return f'{system}-{arch}'


def safe_parts(name):
    if '\\' in name or name.startswith('/') or ':' in name or any(ord(c) < 32 or ord(c) == 127 for c in name):
        raise ValueError('Unsafe archive path')
    parts = name.rstrip('/').split('/')
    for p in parts:
        if not p or p in {'.', '..'} or p.endswith((' ', '.')) or p.split('.')[0].upper() in RESERVED or any(c in p for c in '<>"|?*'):
            raise ValueError('Unsafe archive path')
    return tuple(parts)


def inspect_bundle(bundle):
    members = bundle.infolist()
    if not members or len(members) > MAX_FILES or sum(m.file_size for m in members) > MAX_BYTES:
        raise ValueError('Archive outside size or file-count limits')
    seen = {}
    entries = []
    for m in members:
        parts = safe_parts(m.filename)
        mode = m.external_attr >> 16 if m.create_system == 3 else 0
        kind = stat.S_IFMT(mode)
        if kind not in (0, stat.S_IFDIR, stat.S_IFREG) or (kind == stat.S_IFDIR and not m.is_dir()) or (kind == stat.S_IFREG and m.is_dir()):
            raise ValueError('Non-regular archive member')
        key = tuple(p.casefold() for p in parts)
        if key in seen:
            raise ValueError('Duplicate archive path')
        seen[key] = (m.is_dir(), parts)
        entries.append((m, parts, mode))
    for key, (_, parts) in seen.items():
        for i in range(1, len(key)):
            prefix = seen.get(key[:i])
            if prefix is not None and (not prefix[0] or prefix[1] != parts[:i]):
                raise ValueError('Ambiguous archive path')
    # Detect implicit directory spelling collisions (e.g. Foo/a, foo/b).
    spellings = {}
    for _, parts, _ in entries:
        for i in range(1, len(parts)+1):
            key = tuple(x.casefold() for x in parts[:i])
            if spellings.setdefault(key, parts[:i]) != parts[:i]:
                raise ValueError('Ambiguous archive directory')
    if not any(not m.is_dir() for m, _, _ in entries):
        raise ValueError('No files to install')
    return entries


def install_archive(archive_path, destination, expected_sha256, rid):
    """Verify digest and safe file names, stage within a user-owned parent, then install."""
    if not re.fullmatch(r'[0-9a-fA-F]{64}', expected_sha256):
        raise ValueError('Expected SHA-256 must come from an authenticated release')
    if rid != current_rid():
        raise ValueError('Package runtime identifier does not match this computer')
    destination = Path(destination).absolute()
    if destination.exists() or destination.is_symlink():
        raise FileExistsError('Destination already exists; choose a fresh version directory')
    if not destination.parent.is_dir():
        raise ValueError('Destination parent must exist and be user-controlled')
    # Do not execute package code or elevate privileges; the caller authenticates the digest.
    with Path(archive_path).open('rb') as source:
        actual = hashlib.file_digest(source, 'sha256').hexdigest()
        if not hmac.compare_digest(actual, expected_sha256.lower()):
            raise ValueError('Package SHA-256 mismatch')
        source.seek(0)
        with zipfile.ZipFile(source) as bundle:
            entries = inspect_bundle(bundle)
            with tempfile.TemporaryDirectory(prefix='.expert-stage-', dir=destination.parent) as temp:
                payload = Path(temp) / 'payload'
                payload.mkdir()
                for member, parts, mode in entries:
                    target = payload.joinpath(*parts)
                    if member.is_dir():
                        target.mkdir(parents=True, exist_ok=True)
                        continue
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with bundle.open(member) as reader, target.open('xb') as writer:
                        shutil.copyfileobj(reader, writer)
                    if os.name != 'nt':
                        target.chmod(0o700 if mode & 0o111 else 0o600)
                # Caller must use an exclusive, user-owned directory (no concurrent installers).
                if destination.exists() or destination.is_symlink():
                    raise FileExistsError('Destination appeared during installation')
                payload.rename(destination)
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--destination', type=Path, required=True)
    parser.add_argument('--sha256', required=True, help='Trusted SHA-256, verified separately')
    parser.add_argument('--rid', required=True, help='Runtime identifier from trusted release metadata')
    args = parser.parse_args()
    try:
        path = install_archive(args.archive, args.destination, args.sha256, args.rid)
    except (ValueError, OSError, zipfile.BadZipFile, RuntimeError) as error:
        parser.exit(1, f'Installation refused: {error}\n')
    print(f'Package installed at {path}; configure and validate before starting.')


if __name__ == '__main__':
    main()
