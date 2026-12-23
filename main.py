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
    class Runs(dict):
        __slots__ = ("letter",)

        def __missing__(self, key):
            run = bytes((self.letter,)) * int(key)
            self[key] = run
            return run

    keys = (b"1", b"2", b"3", b"4", b"5", b"6", b"7", b"8", b"9")
    by_letter = [None] * 256
    for letter in range(97, 123):
        single = bytes((letter,))
        runs = Runs(zip(keys, (single, single * 2, single * 3, single * 4,
                                single * 5, single * 6, single * 7,
                                single * 8, single * 9)))
        runs.letter = letter
        by_letter[letter] = runs
    letters = data.translate(None, b"0123456789\n")
    counts = data.translate(
        bytes.maketrans(b"abcdefghijklmnopqrstuvwxyz\n", b" " * 27)).split()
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
