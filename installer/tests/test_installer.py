import hashlib
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch
from install import install_archive, current_rid


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.archive = self.root / 'component.zip'
        self.target = self.root / 'installed'

    def bundle(self, files):
        with zipfile.ZipFile(self.archive, 'w') as archive:
            for name, value in files.items():
                archive.writestr(name, value)
        return hashlib.sha256(self.archive.read_bytes()).hexdigest()

    def invoke(self, sha, rid=None):
        return install_archive(self.archive, self.target, sha, rid or current_rid())

    def test_installs_verified_file(self):
        self.invoke(self.bundle({'Expert.dll': b'fixture', 'config/app.json': b'{}'}))
        self.assertEqual((self.target / 'Expert.dll').read_bytes(), b'fixture')
        self.assertEqual((self.target / 'config/app.json').read_bytes(), b'{}')

    def test_digest_mismatch_fails_without_installing(self):
        self.bundle({'Expert.dll': b'fixture'})
        with self.assertRaises(ValueError):
            self.invoke('0'*64)
        self.assertFalse(self.target.exists())

    def test_path_traversal_rejected(self):
        sha = self.bundle({'../outside.txt': b'bad'})
        with self.assertRaises(ValueError):
            self.invoke(sha)
        self.assertFalse((self.root / 'outside.txt').exists())
        self.assertFalse(self.target.exists())

    def test_windows_drive_not_accepted(self):
        sha = self.bundle({'C:/outside.txt': b'bad'})
        with self.assertRaises(ValueError):
            self.invoke(sha)
        self.assertFalse(self.target.exists())

    def test_existing_install_not_overwritten(self):
        self.target.mkdir()
        (self.target / 'keep').write_text('keep')
        with self.assertRaises(FileExistsError):
            self.invoke(self.bundle({'Expert.dll': b'fixture'}))
        self.assertEqual((self.target / 'keep').read_text(), 'keep')

    def test_wrong_platform_rejected(self):
        sha = self.bundle({'Expert.dll': b'fixture'})
        with self.assertRaises(ValueError):
            self.invoke(sha, 'not-a-rid')
        self.assertFalse(self.target.exists())

    def test_case_collision_rejected(self):
        sha = self.bundle({'A.txt': b'one', 'a.txt': b'two'})
        with self.assertRaises(ValueError):
            self.invoke(sha)
        self.assertFalse(self.target.exists())

    def test_symbolic_link_rejected(self):
        with zipfile.ZipFile(self.archive,'w') as archive:
            info=zipfile.ZipInfo('link')
            info.create_system=3
            info.external_attr=(0o120777 << 16)
            archive.writestr(info, '/tmp/outside')
        with self.assertRaises(ValueError):
            self.invoke(hashlib.sha256(self.archive.read_bytes()).hexdigest())
        self.assertFalse(self.target.exists())

if __name__ == '__main__':
    unittest.main()
