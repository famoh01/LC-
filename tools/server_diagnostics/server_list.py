"""Decode the 2018 LoginServer's PlayerNumMsg response with strict bounds."""
import struct


def parse_player_num(data):
    if not data or data[0] != 34:
        raise ValueError('not MSG_LOGINSERV_PLAYER')
    pos = 1
    def integer():
        nonlocal pos
        if pos + 4 > len(data):
            raise ValueError('truncated integer')
        value = struct.unpack_from('>i', data, pos)[0]
        pos += 4
        return value
    recent_server, recent_sub, connectors, index, server, count = (integer() for _ in range(6))
    if not 0 <= count <= 100 or not 0 < connectors <= 100 or not 0 < index <= connectors:
        raise ValueError('invalid server list counts')
    if pos >= len(data):
        raise ValueError('missing recommendation flag')
    flag = data[pos]
    pos += 1
    subservers = []
    for _ in range(count):
        sub = integer()
        population = integer()
        end = data.find(b'\0', pos)
        if end < 0:
            raise ValueError('unterminated address')
        address = data[pos:end].decode('ascii')
        pos = end + 1
        port = integer()
        subservers.append({'sub': sub, 'population': population, 'address': address, 'port': port})
    if pos != len(data):
        raise ValueError('unexpected trailing data')
    return {'recent_server': recent_server, 'recent_sub': recent_sub, 'connectors': connectors,
            'index': index, 'server': server, 'flag': flag, 'subservers': subservers}
