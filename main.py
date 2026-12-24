import os

name = os.listdir("/input")[0]
data = os.read(os.open("/input/" + name, 0), 1048576)
n = len(data) - 1
if n < 1024:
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
    result = b"".join(out)
else:
    letters = data.translate(None, b"0123456789\n")
    # Extra digits beyond one per pair bound the multi-digit pair count;
    # past roughly a thousand of them the per-segment overhead of the
    # aligned path stops paying, so fall through to the cache path.
    if len(data) - 2 * len(letters) - 1 <= 1000:
        # Few multi-digit counts: the stretches between them are aligned
        # two-byte pairs, so one list lookup per pair (letter | digit << 8)
        # resolves a whole stretch through C-level map/join. Multi-digit
        # pairs are located with a class-string scan and expanded directly.
        cls = data.translate(bytes.maketrans(
            b"abcdefghijklmnopqrstuvwxyz0123456789\n",
            b"a" * 26 + b"0" * 10 + b"a"))
        table = [b""] * 65536
        for digit in range(49, 58):
            base = digit << 8
            table[base + 97:base + 123] = [
                bytes((letter,)) * (digit - 48)
                for letter in range(97, 123)]
        get = table.__getitem__
        pieces = []
        start = 0
        while True:
            i = cls.find(b"a00", start)
            if i < 0:
                break
            if i > start:
                pieces.append(b"".join(
                    map(get, memoryview(data[start:i]).cast("H"))))
            end = cls.find(b"a", i + 1)
            if end < 0:
                end = n
            pieces.append(bytes((data[i],)) * int(data[i + 1:end]))
            start = end
        if start < n:
            pieces.append(b"".join(
                map(get, memoryview(data[start:n]).cast("H"))))
        result = b"".join(pieces)
    else:
        # Many multi-digit counts: bulk translate/split parsing and a
        # preseeded per-letter run cache resolved by C-level map. Counts
        # above the preseeded range fill the cache on first sight.
        class Runs(dict):
            __slots__ = ("letter",)

            def __missing__(self, key):
                run = bytes((self.letter,)) * int(key)
                self[key] = run
                return run

        keys = (b"1", b"2", b"3", b"4", b"5", b"6", b"7", b"8", b"9",
                b"10", b"11", b"12", b"13", b"14", b"15", b"16", b"17",
                b"18", b"19", b"20")
        by_letter = [None] * 256
        for letter in range(97, 123):
            single = bytes((letter,))
            runs = Runs(zip(keys, (
                single, single * 2, single * 3, single * 4, single * 5,
                single * 6, single * 7, single * 8, single * 9,
                single * 10, single * 11, single * 12, single * 13,
                single * 14, single * 15, single * 16, single * 17,
                single * 18, single * 19, single * 20)))
            runs.letter = letter
            by_letter[letter] = runs
        counts = data.translate(
            bytes.maketrans(b"abcdefghijklmnopqrstuvwxyz\n",
                            b" " * 27)).split()
        result = b"".join(map(dict.__getitem__,
                               map(by_letter.__getitem__, letters), counts))
fd = os.open("/output/" + name[:-3] + ".out",
             os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
written = os.writev(fd, (result, b"\n"))
if written < len(result) + 1:
    # Rare partial write: resend whatever the first writev did not take.
    rest = memoryview(result + b"\n")[written:]
    while rest:
        rest = rest[os.write(fd, rest):]
os._exit(0)
