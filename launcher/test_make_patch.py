import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from make_patch import snapshot

class PatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.client = self.base / 'client'
        (self.client / 'Bin').mkdir(parents=True)
        (self.client / 'Bin' / 'Nksp.exe').write_bytes(b'test file')
    def tearDown(self):
        self.tmp.cleanup()
    def test_snapshot_and_hash(self):
        out = self.base / 'patch'
        self.assertEqual(snapshot(self.client, out, 'test', 'Bin/Nksp.exe'), 1)
        manifest = json.loads((out / 'manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(manifest['files'][0]['sha256'], hashlib.sha256(b'test file').hexdigest())
        self.assertEqual((out / 'files/Bin/Nksp.exe').read_bytes(), b'test file')
        with self.assertRaises(ValueError): snapshot(self.client, out, 'v2', 'Bin/Nksp.exe')
    def test_missing_executable_fails_without_publishing(self):
        out = self.base / 'patch'
        with self.assertRaises(ValueError): snapshot(self.client, out, 'v', 'missing.exe')
        self.assertFalse(out.exists())
    def test_reject_reserved_and_nested_output(self):
        with self.assertRaises(ValueError): snapshot(self.client, self.client / 'patch', 'v', 'Bin/Nksp.exe')
        (self.client / 'launcher.json').write_text('{}')
        with self.assertRaises(ValueError): snapshot(self.client, self.base / 'patch', 'v', 'Bin/Nksp.exe')
    def test_symlink(self):
        try: (self.client / 'link').symlink_to(self.client / 'Bin', target_is_directory=True)
        except OSError: self.skipTest('symlink unavailable')
        with self.assertRaises(ValueError): snapshot(self.client, self.base / 'patch', 'v', 'Bin/Nksp.exe')

if __name__ == '__main__': unittest.main()
