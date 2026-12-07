#!/usr/bin/env python3
"""templates/qr.py: a QR code encoder in the standard library, for the brand's QR style (plan section 6, "QR codes").

  python3 templates/qr.py --self-test    known codewords, format bits and one whole known matrix

Byte mode, versions 1 to 10, error correction M (about 15% of codewords recoverable), the mask with the lowest
penalty (ISO/IEC 18004 section 7.8.3). matrix(text) returns rows of booleans, True for a dark module, with no
quiet zone; templates/build.py draws them in navy on white with the four-module quiet zone the standard requires.
No dependency, so the build needs nothing beyond Pillow and PyYAML.
"""
import hashlib
import sys

# Version: (total codewords, EC codewords per block, [(blocks, data codewords per block), ...]) at level M.
TABLE_M = {
    1: (26, 10, [(1, 16)]), 2: (44, 16, [(1, 28)]), 3: (70, 26, [(1, 44)]), 4: (100, 18, [(2, 32)]),
    5: (134, 24, [(2, 43)]), 6: (172, 16, [(4, 27)]), 7: (196, 18, [(4, 31)]), 8: (242, 22, [(2, 38), (2, 39)]),
    9: (292, 22, [(3, 36), (2, 37)]), 10: (346, 26, [(4, 43), (1, 44)]),
}
ALIGN = {1: [], 2: [6, 18], 3: [6, 22], 4: [6, 26], 5: [6, 30], 6: [6, 34], 7: [6, 22, 38], 8: [6, 24, 42],
         9: [6, 26, 46], 10: [6, 28, 50]}
LEVEL_M = 0b00  # the two error-correction bits of the format information for level M

# GF(256) with the QR polynomial x^8 + x^4 + x^3 + x^2 + 1.
EXP, LOG = [0] * 512, [0] * 256
_x = 1
for _i in range(255):
    EXP[_i], LOG[_x] = _x, _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    EXP[_i] = EXP[_i - 255]


def rs_ec(data, n):
    """The n Reed-Solomon error-correction codewords for one block of data codewords."""
    gen = [1]
    for i in range(n):
        nxt = [0] * (len(gen) + 1)
        for j, c in enumerate(gen):
            nxt[j] ^= c
            nxt[j + 1] ^= EXP[LOG[c] + i] if c else 0
        gen = nxt
    rem = list(data) + [0] * n
    for i in range(len(data)):
        c = rem[i]
        if c:
            for j in range(1, len(gen)):
                if gen[j]:
                    rem[i + j] ^= EXP[LOG[c] + LOG[gen[j]]]
    return rem[len(data):]


def codewords(text):
    """(version, final interleaved codewords) for text in byte mode at level M."""
    raw = text.encode("utf-8")
    for version, (total, ec, groups) in TABLE_M.items():
        capacity = sum(b * d for b, d in groups)
        count_bits = 8 if version < 10 else 16
        if 4 + count_bits + 8 * len(raw) <= 8 * capacity:
            break
    else:
        raise ValueError(f"too long for version 10-M: {len(raw)} bytes")
    bits = [0, 1, 0, 0] + [int(b) for b in format(len(raw), f"0{count_bits}b")]
    for byte in raw:
        bits += [int(b) for b in format(byte, "08b")]
    bits += [0] * min(4, 8 * capacity - len(bits))
    bits += [0] * (-len(bits) % 8)
    data = [int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, len(bits), 8)]
    pad = (0xEC, 0x11)
    data += [pad[i % 2] for i in range(capacity - len(data))]
    blocks, at = [], 0
    for count, size in groups:
        for _ in range(count):
            blocks.append(data[at:at + size])
            at += size
    out = []
    for i in range(max(len(b) for b in blocks)):
        out += [b[i] for b in blocks if i < len(b)]
    ecs = [rs_ec(b, ec) for b in blocks]
    for i in range(ec):
        out += [e[i] for e in ecs]
    assert len(out) == total
    return version, out


def bch(value, poly, length):
    """value followed by its BCH remainder under poly; length is the remainder's bit count."""
    v = value << length
    top = poly.bit_length()
    while v.bit_length() >= top:
        v ^= poly << (v.bit_length() - top)
    return (value << length) | v


def format_bits(mask):
    return bch((LEVEL_M << 3) | mask, 0b10100110111, 10) ^ 0b101010000010010


MASKS = [
    lambda r, c: (r + c) % 2 == 0, lambda r, c: r % 2 == 0, lambda r, c: c % 3 == 0, lambda r, c: (r + c) % 3 == 0,
    lambda r, c: (r // 2 + c // 3) % 2 == 0, lambda r, c: (r * c) % 2 + (r * c) % 3 == 0,
    lambda r, c: ((r * c) % 2 + (r * c) % 3) % 2 == 0, lambda r, c: ((r + c) % 2 + (r * c) % 3) % 2 == 0,
]


def base(version):
    """(modules, reserved) with the function patterns placed; reserved marks every module data may not use."""
    n = 17 + 4 * version
    m = [[False] * n for _ in range(n)]
    res = [[False] * n for _ in range(n)]

    def put(r, c, dark):
        m[r][c], res[r][c] = dark, True
    for r0, c0 in ((0, 0), (0, n - 7), (n - 7, 0)):
        for r in range(-1, 8):
            for c in range(-1, 8):
                rr, cc = r0 + r, c0 + c
                if 0 <= rr < n and 0 <= cc < n:
                    ring = max(abs(r - 3), abs(c - 3))
                    put(rr, cc, ring != 2 and ring != 4)
    for i in range(8, n - 8):
        put(6, i, i % 2 == 0)
        put(i, 6, i % 2 == 0)
    pos = ALIGN[version]
    for r in pos:
        for c in pos:
            if (r, c) in ((pos[0], pos[0]), (pos[0], pos[-1]), (pos[-1], pos[0])):  # under a finder pattern
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    put(r + dr, c + dc, max(abs(dr), abs(dc)) != 1)
    for i in range(9):  # format areas, filled in later
        if not res[8][i]:
            put(8, i, False)
        if not res[i][8]:
            put(i, 8, False)
    for i in range(8):
        put(8, n - 1 - i, False)
        put(n - 1 - i, 8, False)
    put(n - 8, 8, True)  # the dark module, inside the lower format area
    if version >= 7:
        v = bch(version, 0b1111100100101, 12)
        for i in range(18):
            bit = bool((v >> i) & 1)
            put(n - 11 + i % 3, i // 3, bit)
            put(i // 3, n - 11 + i % 3, bit)
    return m, res


def place(m, res, cws):
    n, bits = len(m), [(cw >> (7 - i)) & 1 for cw in cws for i in range(8)]
    k, col, upward = 0, n - 1, True
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(n - 1, -1, -1) if upward else range(n)
        for r in rows:
            for c in (col, col - 1):
                if not res[r][c]:
                    m[r][c] = bool(bits[k]) if k < len(bits) else False
                    k += 1
        upward, col = not upward, col - 2


def apply_format(m, mask):
    n, f = len(m), format_bits(mask)
    bit = lambda i: bool((f >> i) & 1)  # noqa: E731
    for i in range(6):
        m[8][i] = bit(14 - i)
    m[8][7], m[8][8], m[7][8] = bit(8), bit(7), bit(6)
    for i in range(6):
        m[5 - i][8] = bit(5 - i)
    for i in range(7):
        m[n - 1 - i][8] = bit(14 - i)
    for i in range(8):
        m[8][n - 8 + i] = bit(7 - i)


def finder_like(s):
    """Rule N3: 40 for each dark-light-dark-dark-dark-light-dark run with four light modules before or after it.
    The quiet zone outside the symbol counts as light, and a counted run is not searched again."""
    pad, score = "0000" + s + "0000", 0
    i = pad.find("1011101")
    while i >= 0:
        if pad[i - 4:i] == "0000" or pad[i + 7:i + 11] == "0000":
            score, nxt = score + 40, i + 7
        else:
            nxt = i + 4
        i = pad.find("1011101", nxt)
    return score


def penalty(m):
    n, score = len(m), 0
    for line in m + [list(col) for col in zip(*m)]:
        run, prev = 0, None
        for v in line:
            run = run + 1 if v == prev else 1
            prev = v
            if run == 5:
                score += 3
            elif run > 5:
                score += 1
        score += finder_like("".join("1" if v else "0" for v in line))
    for r in range(n - 1):
        for c in range(n - 1):
            if m[r][c] == m[r][c + 1] == m[r + 1][c] == m[r + 1][c + 1]:
                score += 3
    dark = sum(map(sum, m))
    score += 10 * (abs(dark * 20 - n * n * 10) // (n * n))
    return score


def matrix(text, mask=None):
    """Rows of booleans for text (True is a dark module), no quiet zone. mask None picks the lowest penalty."""
    version, cws = codewords(text)
    best = None
    for k in ([mask] if mask is not None else range(8)):
        m, res = base(version)
        place(m, res, cws)
        for r in range(len(m)):
            for c in range(len(m)):
                if not res[r][c] and MASKS[k](r, c):
                    m[r][c] = not m[r][c]
        apply_format(m, k)
        p = penalty(m)
        if best is None or p < best[0]:
            best = (p, m)
    return best[1]


def self_test():
    errors = []
    # The worked example in ISO/IEC 18004 Annex I and Thonky's tutorial: "01234567" is numeric there, so check the
    # parts this encoder shares with it instead: the RS block for HELLO WORLD 1-M and the format string for M, mask 0.
    hello = [32, 91, 11, 120, 209, 114, 220, 77, 67, 64, 236, 17, 236, 17, 236, 17]
    if rs_ec(hello, 10) != [196, 35, 39, 119, 235, 215, 231, 226, 93, 23]:
        errors.append("Reed-Solomon codewords for HELLO WORLD 1-M")
    if format(format_bits(0), "015b") != "101010000010010":
        errors.append("format bits for M, mask 0")
    if format(format_bits(5), "015b") != "100000011001110":
        errors.append("format bits for M, mask 5")
    if format(bch(7, 0b1111100100101, 12), "018b") != "000111110010010100":
        errors.append("version 7 information bits")
    for text, version in (("https://coloradostartups.org", 3), ("https://spacepeak.co", 2), ("x" * 200, 10)):
        v, cws = codewords(text)
        if v != version or len(cws) != TABLE_M[v][0]:
            errors.append(f"version for {len(text)} bytes: {v}")
        m = matrix(text)
        if len(m) != 17 + 4 * version or any(len(row) != len(m) for row in m):
            errors.append(f"matrix size for {len(text)} bytes")
    # One whole matrix, so data placement, interleaving and masking have a guard too (#170). The vector was checked
    # outside this file on 2026-12-07: macOS CoreImage's CIQRCodeGenerator (level M) drew the same 29 by 29 modules,
    # and its CIDetector read the text back as version 3, level M, mask 2.
    rows = "\n".join("".join("1" if x else "0" for x in row) for row in matrix("https://coloradostartups.org"))
    if hashlib.sha256(rows.encode()).hexdigest() != "f5a61db6a4683b592bd5dcc188e849c451d74f9a0c1db57a7d97c6378816de03":
        errors.append("the whole matrix for https://coloradostartups.org")
    try:
        codewords("x" * 400)
        errors.append("400 bytes should not fit version 10-M")
    except ValueError:
        pass
    for e in errors:
        print("qr self-test FAIL:", e)
    print("qr self-test:", "FAIL" if errors else "PASS")
    return 1 if errors else 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        sys.exit(self_test())
    print("usage: qr.py --self-test", file=sys.stderr)
    sys.exit(2)
