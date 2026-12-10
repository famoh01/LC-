import struct
import unittest
from fix_thai_persistent_config import decode, encode, patch


class TestPersistentConfig(unittest.TestCase):
    def test_roundtrip(self):
        for n in range(0, 40):
            data = bytes(range(n))
            self.assertEqual(decode(encode(data)), data)

    def test_patch_preserves_other_content_and_tail(self):
        text=b'hello;\r\npersistent extern INDEX g_iCountry=(INDEX)25;\r\nbye;'
        raw=struct.pack('<i',len(text))+encode(text)+b'trailing'
        got=patch(raw)
        n=struct.unpack_from('<i',got)[0]
        self.assertEqual(decode(got[4:4+n]), text.replace(b'(INDEX)25;',b'(INDEX)3;'))
        self.assertEqual(got[4+n:],b'trailing')

    def test_reject_missing_duplicate_and_truncated(self):
        for text in (b'other', b'persistent extern INDEX g_iCountry=(INDEX)1;'*2):
            with self.assertRaises(ValueError): patch(struct.pack('<i',len(text))+encode(text))
        with self.assertRaises(ValueError): patch(b'\xff\xff\xff\x7f')

if __name__ == '__main__': unittest.main()
