"""Build the reproducible observer ZIP and SHA-256 sidecar (Python 3)."""
import argparse
import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="directory for the two release assets")
    args = parser.parse_args()
    tools = Path(__file__).resolve().parents[1] / "tools"
    source = tools / "chrome-observer"
    entries = [(f"chrome-observer/{item.name}", item)
               for item in sorted(source.iterdir())
               if item.is_file() and (item.name == "manifest.json" or item.suffix in {".js", ".html", ".css"})]
    entries.append(("chrome-observer-updater.py", tools / "chrome-observer-updater.py"))
    args.output.mkdir(parents=True, exist_ok=True)
    dest = args.output / "gyeongju-chrome-observer.zip"
    with ZipFile(dest, "w") as archive:
        for name, item in entries:
            member = ZipInfo(name)
            member.external_attr = 0o100644 << 16
            archive.writestr(member, item.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)
    digest = hashlib.sha256(dest.read_bytes()).hexdigest()
    dest.with_suffix(".zip.sha256").write_text(f"{digest}  {dest.name}\n", encoding="ascii", newline="\n")
    print(dest, digest)


if __name__ == "__main__":
    main()
