#!/usr/bin/env python3
"""Check or update the unpacked Gyeongju observer; never execute downloaded files."""
import argparse
from contextlib import contextmanager
import hashlib
import hmac
import io
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, HTTPRedirectHandler, build_opener
import zipfile
import zlib

REPO = "hslcrb/gyeongju-digital-twin"
EXTENSION = "chrome-observer"
ARCHIVE = "gyeongju-chrome-observer.zip"
CHECKSUM = ARCHIVE + ".sha256"
RELEASES = f"https://api.github.com/repos/{REPO}/releases?per_page=100"
DOWNLOAD = f"https://github.com/{REPO}/releases/download/"
VERSION = r"(?:0|[1-9][0-9]{0,4})\.(?:0|[1-9][0-9]{0,4})\.(?:0|[1-9][0-9]{0,4})"
CDN = {"release-assets.githubusercontent.com", "objects.githubusercontent.com",
       "github-releases.githubusercontent.com"}
ZIP_LIMIT = 2 * 1024 * 1024
UNPACKED_LIMIT = 4 * 1024 * 1024
FILE_LIMIT = 1024 * 1024
RELEASES_LIMIT = 4 * 1024 * 1024
MEMBER_LIMIT = 64
MANIFEST_LIMIT = 32 * 1024
PERMISSIONS = {"activeTab", "scripting"}
WORKER = {"service_worker": "release-worker.js", "type": "module"}
ALARM_RELEASE = (1, 3, 0)
REQUIRED_FILES = {"manifest.json", "popup.html", "popup.js", "popup.css", "probe.js", "report.js"}
EXT_FILE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}\.(?:js|html|css|json)", re.ASCII)
MT_FIELDS = {"manifest_version", "name", "version", "description", "minimum_chrome_version",
             "permissions", "action", "background"}
A_FIELDS = {"default_popup", "default_title"}
BUNDLED_HELPERS = {"chrome-observer-updater.py", "updater.py"}
RESERVED_NAME = re.compile(r"(?i:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])")


class UpdateError(Exception):
    """Action refused or interrupted without a successful installation."""


def safe_cdn(url):
    try:
        parsed = urlsplit(url)
        return (parsed.scheme == "https" and parsed.netloc in CDN
                and parsed.path.startswith("/") and not parsed.fragment)
    except ValueError:
        return False


class ReleaseRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Listing JSON may not redirect. A pinned public download may go only
        # to a bounded set of GitHub's HTTPS release asset hosts.
        if not (req.full_url.startswith(DOWNLOAD) or safe_cdn(req.full_url)) or not safe_cdn(newurl):
            raise UpdateError("Unexpected GitHub redirect; update refused")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url, limit):
    pinned_asset = re.fullmatch(re.escape(DOWNLOAD) + r"chrome-observer-v" + VERSION
                                + "/" + re.escape(ARCHIVE) + r"(?:\.sha256)?", url)
    if url != RELEASES and not pinned_asset:
        raise UpdateError("Unexpected release URL")
    request = Request(url, headers={"User-Agent": "Gyeongju-Chrome-Observer-Updater/1",
                                    "Accept": "application/vnd.github+json" if url == RELEASES else "application/octet-stream",
                                    "Accept-Encoding": "identity"})
    if url == RELEASES:
        request.add_header("X-GitHub-Api-Version", "2022-11-28")
    try:
        with build_opener(ReleaseRedirects()).open(request, timeout=20) as response:
            final_url = response.geturl()
            if final_url != url and not (pinned_asset and safe_cdn(final_url)):
                raise UpdateError("Unexpected final release URL")
            allowed = response.read(limit + 1)
    except HTTPError as error:
        raise UpdateError(f"GitHub returned HTTP {error.code}; try again later") from error
    except (URLError, TimeoutError) as error:
        raise UpdateError("Could not contact GitHub securely; try again later") from error
    if len(allowed) > limit:
        raise UpdateError("GitHub payload exceeds the size limit")
    return allowed


def parse_json(data):
    def no_duplicates(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise UpdateError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=no_duplicates)
    except (ValueError, RecursionError) as error:
        raise UpdateError("Invalid UTF-8 JSON") from error


def version_tuple(value):
    if not isinstance(value, str) or not re.fullmatch(VERSION, value):
        raise UpdateError("Expected a three-part Chrome version")
    result = tuple(map(int, value.split(".")))
    if not any(result) or max(result) > 65535:
        raise UpdateError("Chrome version outside the permitted range")
    return result


def manifest_version(data):
    if len(data) > MANIFEST_LIMIT:
        raise UpdateError("Manifest exceeds the size limit")
    manifest = parse_json(data)
    if not isinstance(manifest, dict) or set(manifest) - MT_FIELDS or manifest.get("manifest_version") != 3:
        raise UpdateError("Unexpected Chrome extension manifest keys")
    version = version_tuple(manifest.get("version"))
    allowed = PERMISSIONS | {"alarms"} if version >= ALARM_RELEASE else PERMISSIONS
    if ((version >= ALARM_RELEASE and manifest.get("background") != WORKER)
            or (version < ALARM_RELEASE and "background" in manifest)):
        raise UpdateError("Unexpected Chrome background declaration")
    permissions = manifest.get("permissions")
    if (not isinstance(permissions, list) or len(permissions) != len(allowed)
            or any(not isinstance(value, str) or value not in allowed for value in permissions)
            or set(permissions) != allowed):
        raise UpdateError("Unexpected Chrome permissions")
    action = manifest.get("action")
    if not isinstance(action, dict) or set(action) - A_FIELDS or action.get("default_popup") != "popup.html":
        raise UpdateError("Unexpected Chrome popup declaration")
    return version


def find_release(current, getter=fetch):
    releases = parse_json(getter(RELEASES, RELEASES_LIMIT))
    if not isinstance(releases, list):
        raise UpdateError("Expected a GitHub Releases list")
    eligible = []
    for release in releases:
        if not isinstance(release, dict) or release.get("draft") is not False or release.get("prerelease") is not False:
            continue
        tag = release.get("tag_name")
        match = re.fullmatch(r"chrome-observer-v(" + VERSION + ")", tag) if isinstance(tag, str) else None
        if not match:
            continue
        try:
            version = version_tuple(match[1])
        except UpdateError:
            continue
        if version > current:
            eligible.append((version, tag, release))
    if not eligible:
        return None
    version, tag, release = max(eligible, key=lambda record: record[0])
    if sum(other[0] == version for other in eligible) != 1:
        raise UpdateError("Duplicate newest observer release")
    assets = release.get("assets")
    if not isinstance(assets, list):
        raise UpdateError("Release has no asset list")
    for name, limit in ((ARCHIVE, ZIP_LIMIT), (CHECKSUM, 1024)):
        matches = [asset for asset in assets if isinstance(asset, dict) and asset.get("name") == name]
        if len(matches) != 1:
            raise UpdateError(f"Newest release is missing exactly one {name}; try again after upload")
        asset = matches[0]
        if (asset.get("browser_download_url") != DOWNLOAD + tag + "/" + name
                or type(asset.get("size")) is not int or not 0 < asset["size"] <= limit):
            raise UpdateError("Unexpected release asset metadata")
    return version, tag


def read_package(version, tag, getter=fetch):
    checksum = getter(DOWNLOAD + tag + "/" + CHECKSUM, 1024)
    match = re.fullmatch(rb"([0-9a-fA-F]{64})(?:[ \t]+\*?" + re.escape(ARCHIVE.encode()) + rb")?\r?\n?", checksum)
    if not match:
        raise UpdateError("Malformed SHA-256 sidecar")
    package = getter(DOWNLOAD + tag + "/" + ARCHIVE, ZIP_LIMIT)
    if len(package) > ZIP_LIMIT or not hmac.compare_digest(hashlib.sha256(package).hexdigest().encode(), match[1].lower()):
        raise UpdateError("ZIP SHA-256 mismatch")
    return inspect_zip(package, version)


def inspect_zip(package, version):
    if len(package) > ZIP_LIMIT:
        raise UpdateError("ZIP exceeds the size limit")
    try:
        with zipfile.ZipFile(io.BytesIO(package)) as archive:
            members = archive.infolist()
            if len(members) > MEMBER_LIMIT:
                raise UpdateError("Too many ZIP members")
            seen, files = set(), {}
            total = 0
            for entry in members:
                name = entry.orig_filename
                folded = name.casefold()
                if (name != entry.filename or folded in seen or entry.flag_bits & 1
                        or entry.compress_type not in {zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED}):
                    raise UpdateError("Unsafe ZIP member metadata")
                seen.add(folded)
                total += entry.file_size
                if entry.file_size > FILE_LIMIT or total > UNPACKED_LIMIT:
                    raise UpdateError("Unpacked ZIP exceeds the size limit")
                raw_mode = entry.external_attr >> 16
                kind = stat.S_IFMT(raw_mode)
                if entry.external_attr & 0x0400:
                    raise UpdateError("ZIP reparse point refused")
                if name == EXTENSION + "/" and entry.is_dir() and kind in {0, stat.S_IFDIR} and not entry.file_size:
                    if raw_mode & (0o7000 | 0o022):
                        raise UpdateError("Unexpected ZIP directory permissions")
                    continue
                if entry.is_dir() or kind not in {0, stat.S_IFREG} or raw_mode & (0o7000 | 0o133):
                    raise UpdateError("Unexpected ZIP member type or permissions")
                if name in BUNDLED_HELPERS:
                    # A release helper is for manual installation only. It does
                    # not replace this process and is never unpacked or run.
                    continue
                prefix = EXTENSION + "/"
                relative = name[len(prefix):] if name.startswith(prefix) else ""
                if not EXT_FILE.fullmatch(relative) or RESERVED_NAME.fullmatch(relative.split(".")[0]):
                    raise UpdateError("Unexpected ZIP path")
                with archive.open(entry) as source:
                    payload = source.read(FILE_LIMIT + 1)
                if len(payload) != entry.file_size:
                    raise UpdateError("Unexpected ZIP payload size")
                files[relative] = payload
    except (zipfile.BadZipFile, NotImplementedError, RuntimeError, EOFError, zlib.error) as error:
        raise UpdateError("Invalid Chrome observer ZIP") from error
    required = REQUIRED_FILES | {"release-worker.js", "release-check.js"} if version >= ALARM_RELEASE else REQUIRED_FILES
    if not required.issubset(files):
        raise UpdateError("Extension bundle is incomplete")
    if manifest_version(files["manifest.json"]) != version:
        raise UpdateError("Chrome version does not match the GitHub release tag")
    return files


def normal_path(path, *, directory):
    """Reject symlinks, mount-like junctions and other reparse points."""
    try:
        info = path.lstat()
    except OSError as error:
        raise UpdateError(f"Cannot inspect {path}: {error}") from error
    status = stat.S_ISDIR if directory else stat.S_ISREG
    if not status(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
        raise UpdateError(f"Refusing unsafe installation path: {path}")


def installed_version(path):
    normal_path(path, directory=True)
    manifest = path / "manifest.json"
    normal_path(manifest, directory=False)
    with manifest.open("rb") as handle:
        return manifest_version(handle.read(MANIFEST_LIMIT + 1))


@contextmanager
def install_lock(parent):
    lock = parent / ".chrome-observer-update.lock"
    try:
        lock.mkdir(mode=0o700)
    except FileExistsError as error:
        raise UpdateError(f"Another update, or a stale lock, exists at {lock}") from error
    try:
        yield
    finally:
        lock.rmdir()


def replace_install(path, files, current, target):
    parent = path.parent
    label = ".".join(map(str, current))
    with tempfile.TemporaryDirectory(prefix=".chrome-observer-stage-", dir=parent) as temporary:
        stage = Path(temporary) / EXTENSION
        stage.mkdir()
        for name, payload in files.items():
            with (stage / name).open("xb") as file:
                file.write(payload)
        if installed_version(stage) != target:
            raise UpdateError("Staged manifest version changed unexpectedly")

        backup_dir = Path(tempfile.mkdtemp(prefix=f".chrome-observer-previous-{label}-", dir=parent))
        backup = backup_dir / EXTENSION
        try:
            os.replace(path, backup)
            os.replace(stage, path)
        except (OSError, KeyboardInterrupt) as error:
            if not backup.exists():
                backup_dir.rmdir()
                raise
            try:
                # A signal may arrive just after the operating system completed
                # the rename but before Python returned. Put our verified stage
                # back before restoring the previous directory.
                if path.exists():
                    if stage.exists():
                        raise UpdateError("Installation path unexpectedly reappeared")
                    os.replace(path, stage)
                os.replace(backup, path)
            except (OSError, UpdateError, KeyboardInterrupt) as rollback:
                if backup.exists():
                    raise UpdateError(f"Could not restore automatically; previous installation remains at {backup}") from rollback
                raise UpdateError(f"Replacement interrupted; check the installation at {path}") from rollback
            backup_dir.rmdir()
            raise UpdateError("Could not replace the extension; restored the previous installation") from error
    return backup


def run(install_dir, apply, getter=fetch):
    # Normalise only parent components specified locally; do not resolve the
    # target itself, as that would hide a link or a Windows junction.
    raw = Path(os.path.abspath(install_dir))
    if raw.name != EXTENSION:
        raise UpdateError(f"Choose the existing {EXTENSION} directory")
    path = raw.parent.resolve(strict=True) / EXTENSION
    parent = path.parent
    if not apply:
        current = installed_version(path)
        release = find_release(current, getter)
        return current, release, None
    with install_lock(parent):
        current = installed_version(path)
        release = find_release(current, getter)
        if release is None:
            return current, None, None
        target, tag = release
        files = read_package(target, tag, getter)
        if installed_version(path) != current:
            raise UpdateError("Installed version changed before replacement")
        return current, release, replace_install(path, files, current, target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true", help="show a newer stable release, without writing files")
    group.add_argument("--apply", action="store_true", help="verify and install a newer stable release in place")
    parser.add_argument("--install-dir", type=Path, default=Path(__file__).resolve().parent / EXTENSION,
                        help="existing unpacked chrome-observer directory (default: next to this script)")
    args = parser.parse_args()
    try:
        current, release, backup = run(args.install_dir, args.apply)
    except (OSError, UpdateError) as error:
        print(f"Update refused: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Update cancelled.", file=sys.stderr)
        return 130
    previous = ".".join(map(str, current))
    if release is None:
        print(f"Up to date ({previous}); no files changed.")
    elif backup is None:
        print(f"Installed: {previous}. Available: {release[1]}. Run with --apply to install.")
    else:
        print(f"Installed {release[1]} at the same path. Previous version: {backup}")
        print("In Chrome, open chrome://extensions and click Reload for this unpacked extension.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
