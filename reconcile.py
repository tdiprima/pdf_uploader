"""Pure logic: decide whether a local PDF is already attached to the Drupal node.

Uploads are not idempotent, so a rerun after a partial or ambiguous failure
(for example a timeout after Drupal already stored the file) would otherwise
upload the same PDF again under a collision-renamed name. Matching on name
plus byte size lets a rerun skip what is already there.
"""

import re
from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Iterable

COLLISION_RENAME_PATTERN = re.compile(r"(.+)_[0-9]+(\.[^.]+)")


@dataclass(frozen=True)
class RemoteFile:
    filename: str
    size: int
    url: str


def original_name(remote_name: str) -> str | None:
    """Undo Drupal's collision rename (x_0.pdf -> x.pdf). None when the name has no such suffix."""
    match = COLLISION_RENAME_PATTERN.fullmatch(remote_name)
    return match[1] + match[2] if match else None


def _take_matches(
    local_files: Iterable[tuple[str, int]], index: dict[tuple[str, int], deque[RemoteFile]]
) -> dict[str, RemoteFile]:
    """Match local files against index, removing each attachment as it is used."""
    matches: dict[str, RemoteFile] = {}
    for name, size in local_files:
        bucket = index.get((name.casefold(), size))
        if bucket:
            matches[name] = bucket.popleft()
    return matches


def match_existing_uploads(
    local_files: Iterable[tuple[str, int]], remote_files: Iterable[RemoteFile]
) -> dict[str, RemoteFile]:
    """Map local names to attached files of equal size, using each attachment at most once.

    Exact names are assigned for every local file before any collision rename,
    so x.pdf cannot claim the x_0.pdf that belongs to a local x_0.pdf.
    """
    local_files = list(local_files)
    by_name: dict[tuple[str, int], deque[RemoteFile]] = defaultdict(deque)
    for remote_file in remote_files:
        by_name[remote_file.filename.casefold(), remote_file.size].append(remote_file)
    matches = _take_matches(local_files, by_name)

    by_original_name: dict[tuple[str, int], deque[RemoteFile]] = defaultdict(deque)
    for bucket in by_name.values():
        for remote_file in bucket:
            name = original_name(remote_file.filename)
            if name is not None:
                by_original_name[name.casefold(), remote_file.size].append(remote_file)
    unmatched = [(name, size) for name, size in local_files if name not in matches]
    return matches | _take_matches(unmatched, by_original_name)
