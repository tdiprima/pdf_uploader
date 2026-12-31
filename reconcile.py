"""Pure logic: decide whether a local PDF is already attached to the Drupal node.

Uploads are not idempotent, so a rerun after a partial or ambiguous failure
(for example a timeout after Drupal already stored the file) would otherwise
upload the same PDF again under a collision-renamed name. Matching on name
plus byte size lets a rerun skip what is already there.
"""

import re
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class RemoteFile:
    filename: str
    size: int
    url: str


def is_same_or_renamed(local_name: str, remote_name: str) -> bool:
    """True when remote_name is local_name or Drupal's collision rename of it (x.pdf -> x_0.pdf)."""
    stem, dot, suffix = local_name.rpartition(".")
    if not dot:
        return False
    pattern = re.escape(stem) + r"(?:_\d+)?" + re.escape(dot + suffix)
    # ASCII-only case folding: Drupal may lowercase names, but nothing more exotic.
    return re.fullmatch(pattern, remote_name, flags=re.IGNORECASE | re.ASCII) is not None


def _is_same_name(local_name: str, remote_name: str) -> bool:
    return local_name.casefold() == remote_name.casefold()


def match_existing_uploads(
    local_files: Iterable[tuple[str, int]], remote_files: Iterable[RemoteFile]
) -> dict[str, RemoteFile]:
    """Map local names to attached files of equal size, using each attachment at most once.

    Exact names are assigned for every local file before any collision rename,
    so x.pdf cannot claim the x_0.pdf that belongs to a local x_0.pdf.
    """
    local_files = list(local_files)
    unused = list(remote_files)
    matches: dict[str, RemoteFile] = {}
    for is_name_match in (_is_same_name, is_same_or_renamed):
        for name, size in local_files:
            if name in matches:
                continue
            for remote_file in unused:
                if remote_file.size == size and is_name_match(name, remote_file.filename):
                    matches[name] = remote_file
                    unused.remove(remote_file)
                    break
    return matches
