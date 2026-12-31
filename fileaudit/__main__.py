"""Command-line entry point for FileAudit."""

import argparse
import json
import sys
from pathlib import Path

from .core import audit, format_bytes


def render_text(report: dict, top: int) -> str:
    lines = [
        f"FileAudit: {report['root']}",
        f"Files: {report['file_count']} | Total: {format_bytes(report['total_bytes'])}",
        "",
        f"Largest files (top {top}):",
    ]
    lines.extend(
        f"  {format_bytes(item['bytes']):>10}  {item['path']}"
        for item in report["largest_files"]
    )
    if not report["largest_files"]:
        lines.append("  None above the size threshold.")
    lines.append("")
    lines.append("Duplicate groups:")
    for group in report["duplicates"]:
        lines.append(f"  {format_bytes(group['bytes_each'])} each; {len(group['paths'])} copies")
        lines.extend(f"    {path}" for path in group["paths"])
    if not report["duplicates"]:
        lines.append("  None found.")
    lines.extend(["", "Space by extension:"])
    lines.extend(
        f"  {extension:>12}  {format_bytes(info['bytes']):>10}  ({info['count']} {'file' if info['count'] == 1 else 'files'})"
        for extension, info in report["extensions"].items()
    )
    if report["errors"]:
        lines.extend(["", f"Read errors ({len(report['errors'])}):"])
        lines.extend(f"  {error['path']}: {error['message']}" for error in report["errors"])
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Audit a folder without modifying it.")
    parser.add_argument("folder", type=Path, help="folder to scan")
    parser.add_argument("--top", type=int, default=10, help="number of large files to show (default: 10)")
    parser.add_argument("--min-size-mb", type=float, default=0, help="minimum size for the large-file list")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--output", type=Path, help="write report to a file instead of stdout")
    args = parser.parse_args(argv)
    if args.top < 0 or args.min_size_mb < 0:
        parser.error("--top and --min-size-mb must be nonnegative")
    root = args.folder.resolve()
    if not root.is_dir():
        parser.error(f"not a directory: {args.folder}")
    report = audit(root, top=args.top, min_size=int(args.min_size_mb * 1024 * 1024))
    output = json.dumps(report, indent=2) + "\n" if args.format == "json" else render_text(report, args.top)
    if args.output:
        try:
            args.output.write_text(output, encoding="utf-8")
        except OSError as exc:
            parser.exit(1, f"fileaudit: cannot write report: {exc}\n")
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

