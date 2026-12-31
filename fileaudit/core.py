"""Filesystem scan and duplicate detection."""

from collections import defaultdict
import hashlib
import os
from pathlib import Path


def format_bytes(size: int) -> str:
    value = float(size)
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if value < 1024 or unit == "TiB":
            return f"{int(value)} B" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1024
    raise AssertionError("unreachable")


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def audit(root: Path, top: int = 10, min_size: int = 0) -> dict:
    root = root.resolve()
    files = []
    errors = []

    def on_error(exc: OSError) -> None:
        errors.append({"path": str(exc.filename or root), "message": str(exc)})

    for directory, dirs, names in os.walk(root, followlinks=False, onerror=on_error):
        dirs[:] = sorted(name for name in dirs if name != ".git" and not (Path(directory) / name).is_symlink())
        for name in sorted(names):
            path = Path(directory) / name
            if path.is_symlink():
                continue
            try:
                size = path.stat().st_size
            except OSError as exc:
                on_error(exc)
                continue
            files.append((path.relative_to(root).as_posix(), path, size))

    by_size = defaultdict(list)
    extensions = defaultdict(lambda: {"count": 0, "bytes": 0})
    for relative, path, size in files:
        by_size[size].append((relative, path))
        extension = path.suffix.lower() or "[none]"
        extensions[extension]["count"] += 1
        extensions[extension]["bytes"] += size

    by_hash = defaultdict(list)
    for size, candidates in by_size.items():
        if len(candidates) < 2:
            continue
        for relative, path in candidates:
            try:
                by_hash[(size, _hash_file(path))].append(relative)
            except OSError as exc:
                on_error(exc)

    duplicates = [
        {"bytes_each": size, "wasted_bytes": size * (len(paths) - 1), "sha256": digest, "paths": sorted(paths)}
        for (size, digest), paths in by_hash.items() if len(paths) > 1
    ]
    duplicates.sort(key=lambda item: (-item["wasted_bytes"], item["paths"][0]))
    largest = sorted((item for item in files if item[2] >= min_size), key=lambda item: (-item[2], item[0]))[:top]
    return {
        "root": str(root),
        "file_count": len(files),
        "total_bytes": sum(size for _, _, size in files),
        "largest_files": [{"path": relative, "bytes": size} for relative, _, size in largest],
        "duplicates": duplicates,
        "extensions": dict(sorted(extensions.items(), key=lambda item: (-item[1]["bytes"], item[0]))),
        "errors": errors,
    }

