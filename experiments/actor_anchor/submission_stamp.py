"""Decode synthetic diagnostic stamps from actual frontend RGB screenshots."""
import binascii


def decode_submission(rgb):
    if not isinstance(rgb, bytes) or len(rgb) != 320 * 224 * 3:
        raise ValueError('invalid synthetic capture geometry')
    copies = []
    for copy in range(2):
        bits = []
        for bit in range(80):
            values = set()
            for dy in range(2):
                for dx in range(2):
                    at = ((copy * 4 + dy) * 320 + bit * 2 + dx) * 3
                    values.add(rgb[at:at + 3])
            if len(values) != 1 or next(iter(values)) not in (b'\0\0\0', b'\xff\xff\xff'):
                raise ValueError('mixed synthetic stamp cell')
            bits.append(next(iter(values)) == b'\xff\xff\xff')
        payload = bytes(sum(int(bits[i + j]) << (7 - j) for j in range(8))
                        for i in range(0, 80, 8))
        copies.append(payload)
    data = copies[0]
    if (copies[0] != copies[1] or data[:2] != b'GN' or
            binascii.crc_hqx(data[:8], 0xffff) != int.from_bytes(data[8:], 'big')):
        raise ValueError('invalid synthetic stamp checksum or copy')
    sequence, mask = int.from_bytes(data[2:6], 'big'), int.from_bytes(data[6:8], 'big')
    if sequence < 1 or mask > 1023:
        raise ValueError('invalid synthetic submission fields')
    return sequence, mask
