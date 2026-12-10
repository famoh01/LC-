import struct
import unittest
from server_list import parse_player_num


class TestServerList(unittest.TestCase):
    def packet(self):
        return bytes([34])+struct.pack('>6iB2i',-1,-1,1,1,1,1,0,1,1999)+b'127.0.0.1\0'+struct.pack('>i',4101)

    def test_online(self):
        got=parse_player_num(self.packet())
        self.assertEqual(got['subservers'][0]['address'],'127.0.0.1')
        self.assertEqual(got['subservers'][0]['port'],4101)

    def test_truncated(self):
        for end in range(len(self.packet())):
            with self.assertRaises(ValueError):
                parse_player_num(self.packet()[:end])

    def test_reject_extra_bytes(self):
        with self.assertRaises(ValueError): parse_player_num(self.packet()+b'X')

    def test_reject_invalid_counts(self):
        packet=bytearray(self.packet())
        struct.pack_into('>i', packet, 21, 9999)
        with self.assertRaises(ValueError): parse_player_num(packet)

if __name__ == '__main__':
    unittest.main()
