"""Extract images and optionally videos from a ZIP, preserving relative paths."""

import argparse
from pathlib import Path
import re
import shutil
import stat
import unicodedata
import zipfile
import zlib


EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff", ".avif", ".heic", ".heif"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi", ".mpg", ".mpeg", ".ts", ".mts"}
MIB = 1024 * 1024
DEVICE = re.compile(r"(?:CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:COM|LPT)[1-9¹²³])", re.I)


def plan(archive, args):
    allowed = EXTENSIONS | VIDEO_EXTENSIONS if args.include_videos else EXTENSIONS
    files = []
    paths = {}
    total = 0
    for item in archive.infolist():
        raw = item.orig_filename
        parts = raw.split("/")
        if item.is_dir() or "__MACOSX" in parts or parts[-1].startswith("._"):
            continue
        if Path(item.filename).suffix.lower() not in allowed:
            continue
        if stat.S_IFMT(item.external_attr >> 16) not in (0, stat.S_IFREG):
            raise ValueError(f"Link or special file rejected: {raw!r}")
        if item.flag_bits & 1:
            raise ValueError(f"Extract encrypted file separately: {raw!r}")

        # Reject aliases and file/directory collisions even on case-sensitive hosts.
        if len(parts) > 128:
            raise ValueError(f"Excessive nesting in image path: {raw!r}")
        for index, part in enumerate(parts):
            if (not part or part.endswith((" ", ".")) or DEVICE.fullmatch(part.split(".")[0].rstrip())
                    or re.search(r'[\\:*?"<>|\x00-\x1f]', part)):
                raise ValueError(f"Unsafe image path: {raw!r}")
            prefix = "/".join(parts[:index + 1])
            key = unicodedata.normalize("NFC", prefix).casefold()
            if key in paths and (paths[key] != prefix or index == len(parts) - 1):
                raise ValueError(f"Duplicate or conflicting image path: {raw!r}")
            paths[key] = prefix if index < len(parts) - 1 else None

        total += item.file_size
        if len(files) >= args.max_files or total > args.max_mib * MIB:
            raise ValueError("ZIP exceeds --max-files or --max-mib. Check the archive before raising limits.")
        files.append((item, Path(*parts)))
    if not files:
        raise ValueError("No supported inputs in the ZIP. For videos, use --include-videos.")
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("new_folder", type=Path, help="New directory under an existing parent")
    parser.add_argument("--include-videos", action="store_true", help="Also extract video candidates")
    parser.add_argument("--max-files", type=int, default=500, help="Maximum files (default 500)")
    parser.add_argument("--max-mib", type=int, default=1024, help="Total uncompressed MiB (default 1024)")
    args = parser.parse_args()
    created = False
    try:
        with zipfile.ZipFile(args.archive) as archive:
            files = plan(archive, args)
            args.new_folder.mkdir()
            created = True
            for item, relative in files:
                path = args.new_folder / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(item) as source, path.open("xb") as output:
                    shutil.copyfileobj(source, output)
    except (OSError, ValueError, RuntimeError, EOFError, zipfile.BadZipFile, zlib.error) as exc:
        hint = " Output incomplete. Retry with a new folder." if created else ""
        parser.error(f"{exc}{hint}")
    print(f"Extracted {len(files)} file(s) to {args.new_folder}")
    for _, relative in files:
        print(relative.as_posix())


if __name__ == "__main__":
    main()
