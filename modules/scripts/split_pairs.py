"""Split interleaved pairs on standard input into two named pipes: split_pairs.py READS_1 READS_2

An aligner reads both pipes in step. Whatever writes them one after the other can wait for a reader that is
waiting for the other pipe. Here each pipe has a thread and a queue, and both queues get the same pairs.
"""

import os
import sys
from queue import Queue
from threading import Thread

BLOCK = 1 << 22


def split(text: bytes) -> tuple[bytes, bytes, bytes]:
    """Reads 1, reads 2, and what is left over after the last complete pair."""
    lines = text.split(b"\n")
    end = (len(lines) - 1) // 8 * 8
    mates = []
    for first in (0, 4):
        mate = [b""] * (end // 2 + 1)
        for line in range(4):
            mate[line:-1:4] = lines[first + line : end : 8]
        mates.append(b"\n".join(mate))
    return mates[0], mates[1], b"\n".join(lines[end:])


def write(path: str, blocks: Queue) -> None:
    try:
        with open(path, "wb") as out:
            while block := blocks.get():
                out.write(block)
    except BrokenPipeError:
        os._exit(1)  # the aligner has stopped


def main() -> None:
    queues = [Queue(maxsize=4), Queue(maxsize=4)]
    writers = [Thread(target=write, args=pair) for pair in zip(sys.argv[1:3], queues, strict=True)]
    for writer in writers:
        writer.start()
    rest = b""
    while chunk := sys.stdin.buffer.read(BLOCK):
        *mates, rest = split(rest + chunk)
        for queue, block in zip(queues, mates, strict=True):
            if block:  # an empty block means the end
                queue.put(block)
    for queue in queues:
        queue.put(b"")
    for writer in writers:
        writer.join()
    if rest:
        sys.exit("the last pair is incomplete")


if __name__ == "__main__":
    main()
