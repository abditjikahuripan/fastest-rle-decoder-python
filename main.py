import os

name = os.listdir("/input")[0]
data = os.read(os.open("/input/" + name, 0), 1048576)
n = len(data) - (data[-1] == 10)


def byte_loop():
    out = []
    i = 0
    while i < n:
        letter = data[i]
        i += 1
        count = data[i] - 48
        i += 1
        while i < n and data[i] < 58:
            count = count * 10 + data[i] - 48
            i += 1
        out.append(bytes((letter,)) * count)
    return [b"".join(out)]


if n < 8192:
    # Small inputs (including a single huge run) need no imports beyond
    # os: a plain byte loop beats paying for struct/operator setup.
    pieces = byte_loop()
elif not n % 2 and data[1:257:2] == b"1" * 128 \
        and data[1:n:2] == b"1" * (n // 2):
    # Every count is one: the decoded line is just the letters, taken
    # with one strided slice. The short sample keeps this check at a
    # few microseconds on inputs that are not all ones.
    pieces = [data[0:n:2]]
else:
    from operator import itemgetter
    from struct import Struct

    # Translating every letter to "s" turns a chunk like b"a10b1" into
    # b"s10s1"; dropping the first byte and appending one "s" gives the
    # struct format b"10s1s". Packing that format with, per pair, a
    # long template of the pair's letter repeated truncates each
    # template to exactly its count, so one C-level pack expands every
    # run in the chunk. Letters come from a second translate that
    # deletes the digits, and itemgetter resolves them to templates
    # without a Python-level loop.
    table = bytes.maketrans(b"abcdefghijklmnopqrstuvwxyz\n", b"s" * 27)

    def expand(size):
        by_letter = [None] * 256
        for letter in range(97, 123):
            by_letter[letter] = bytes((letter,)) * size
        pieces = []
        padded = False
        start = 0
        while start < n:
            # About 12 KB of input per pack was the local sweet spot:
            # smaller chunks pay per-chunk translate/Struct overhead,
            # one whole-input pack builds a 100k-argument tuple.
            end = start + 12288
            if end >= n:
                end = n
            else:
                # Advance to the next pair boundary: the byte after a
                # run of digits is the next letter (or the final LF).
                while 48 <= data[end] <= 57:
                    end += 1
            seg = data[start:end]
            piece = Struct(seg.translate(table)[1:] + b"s").pack(
                *itemgetter(*seg.translate(None, b"0123456789\n"))(
                    by_letter))
            if not padded and b"\x00" in piece:
                # A count longer than the template was null-padded by
                # pack instead of repeated; caller retries bigger.
                padded = True
            pieces.append(piece)
            start = end
        return pieces, padded

    pieces, padded = expand(16384)
    if padded:
        # Rare: some count exceeds 16384. The output cap is 1,000,000,
        # so templates that long always cover the largest count.
        pieces, padded = expand(1000000)

pieces.append(b"\n")
fd = os.open("/output/" + name[:-3] + ".out",
             os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
written = os.writev(fd, pieces)
total = sum(map(len, pieces))
if written < total:
    # Rare partial write: resend whatever the first writev did not take.
    rest = memoryview(b"".join(pieces))[written:]
    while rest:
        rest = rest[os.write(fd, rest):]
os._exit(0)
