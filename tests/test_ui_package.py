import io
import tarfile
from pathlib import Path

import pytest

from just_pipelines.ui import AR_MAGIC, unpack


def _member(name: str, content: bytes) -> bytes:
    header = f"{name:<16}{0:<12}{0:<6}{0:<6}{'100644':<8}{len(content):<10}`\n".encode()
    return header + content + b"\n" * (len(content) % 2)


def test_the_files_of_a_debian_package_are_written(tmp_path: Path) -> None:
    packed = io.BytesIO()
    with tarfile.open(fileobj=packed, mode="w:gz") as files:
        info = tarfile.TarInfo("./usr/bin/tool")
        info.size, info.mode = 4, 0o755
        files.addfile(info, io.BytesIO(b"text"))
    # An odd length, so that the padding matters.
    package = AR_MAGIC + _member("debian-binary", b"2.0") + _member("data.tar.gz", packed.getvalue())
    unpack(package, tmp_path)
    tool = tmp_path / "usr/bin/tool"
    assert tool.read_text() == "text" and tool.stat().st_mode & 0o100
    with pytest.raises(ValueError, match="not a Debian package"):
        unpack(b"something else", tmp_path)
