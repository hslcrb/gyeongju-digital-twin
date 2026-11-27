"""Run offline: python3 tests/chrome-observer-updater.test.py"""
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import stat
import tempfile
import unittest
from unittest.mock import patch
import warnings
import zipfile

spec = importlib.util.spec_from_file_location("updater", Path(__file__).resolve().parents[1] / "tools/chrome-observer-updater.py")
updater = importlib.util.module_from_spec(spec)
spec.loader.exec_module(updater)


def manifest(version="1.1.0", **kwargs):
    return json.dumps(dict({
        "manifest_version": 3, "name": "Test", "version": version,
        "description": "Local observer", "minimum_chrome_version": "95",
        "permissions": ["activeTab", "scripting"],
        "action": {"default_popup": "popup.html", "default_title": "Test"},
    }, **kwargs)).encode()


def archive(manifest_bytes=None, extras=(), skipped=()):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as package:
        for name in updater.REQUIRED_FILES - {"manifest.json"} - set(skipped):
            package.writestr("chrome-observer/" + name, b"new fixture")
        if "manifest.json" not in skipped:
            package.writestr("chrome-observer/manifest.json", manifest_bytes if manifest_bytes is not None else manifest())
        for name, content in extras:
            package.writestr(name, content)
    return buf.getvalue()


def release(version, package, *, draft=False, prerelease=False):
    tag = "chrome-observer-v" + version
    return {
        "tag_name": tag, "draft": draft, "prerelease": prerelease,
        "assets": [
            {"name": name, "size": size, "browser_download_url": updater.DOWNLOAD + tag + "/" + name}
            for name, size in [(updater.ARCHIVE, len(package)), (updater.CHECKSUM, 95)]
        ],
    }


class MockReleases:
    def __init__(self, package, releases=None, sha_file=None):
        self.package = package
        self.releases = [release("1.1.0", package)] if releases is None else releases
        self.sha_file = sha_file if sha_file is not None else (
            hashlib.sha256(package).hexdigest() + "  " + updater.ARCHIVE + "\n"
        ).encode()
        self.calls = []

    def __call__(self, url, limit):
        self.calls.append(url)
        if url == updater.RELEASES:
            data = json.dumps(self.releases).encode()
        elif url.endswith("/" + updater.CHECKSUM):
            data = self.sha_file
        elif url.endswith("/" + updater.ARCHIVE):
            data = self.package
        else:
            raise AssertionError(url)
        assert len(data) <= limit
        return data


class UpdaterTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.TemporaryDirectory()
        self.addCleanup(self.root.cleanup)
        self.parent = Path(self.root.name)
        self.path = self.parent / updater.EXTENSION
        self.path.mkdir()
        (self.path / "manifest.json").write_bytes(manifest("1.0.0"))
        (self.path / "probe.js").write_bytes(b"old fixture")
        (self.parent / "chrome-observer-updater.py").write_bytes(b"installed helper")

    def assert_pristine(self):
        self.assertEqual(updater.installed_version(self.path), (1, 0, 0))
        self.assertEqual((self.path / "probe.js").read_bytes(), b"old fixture")
        self.assertCountEqual([p.name for p in self.parent.iterdir()],
                              ["chrome-observer", "chrome-observer-updater.py"])

    def test_check_only_lists_newest_matching_stable_release(self):
        package = archive()
        getter = MockReleases(package, [
            release("1.3.0", package, draft=True), release("1.2.0", package, prerelease=True),
            release("1.0.0", package), release("1.1.0", package), release("0.9.0", package),
            {**release("1.1.0", package), "tag_name": "v9.0.0"},
        ])
        current, available, backup = updater.run(self.path, False, getter)
        self.assertEqual(current, (1, 0, 0))
        self.assertEqual(available, ((1, 1, 0), "chrome-observer-v1.1.0"))
        self.assertIsNone(backup)
        self.assertEqual(getter.calls, [updater.RELEASES])
        self.assert_pristine()

    def test_apply_keeps_loaded_path_and_previous_version(self):
        package = archive(extras=[("chrome-observer/capture.js", b"capture"),
                                  ("chrome-observer-updater.py", b"must not replace helper")])
        getter = MockReleases(package)
        current, available, backup = updater.run(self.path, True, getter)
        self.assertEqual(current, (1, 0, 0))
        self.assertEqual(available[0], (1, 1, 0))
        self.assertEqual(updater.installed_version(self.path), (1, 1, 0))
        self.assertEqual(updater.installed_version(backup), (1, 0, 0))
        self.assertEqual((backup / "probe.js").read_bytes(), b"old fixture")
        self.assertEqual((self.path / "capture.js").read_bytes(), b"capture")
        self.assertEqual((self.parent / "chrome-observer-updater.py").read_bytes(), b"installed helper")
        self.assertFalse((self.parent / ".chrome-observer-update.lock").exists())
        self.assertFalse(any(self.parent.glob(".chrome-observer-stage-*")))

    def test_alarm_release_allows_only_the_exact_worker_and_permissions(self):
        extras = [("chrome-observer/release-worker.js", b"worker"),
                  ("chrome-observer/release-check.js", b"checker")]
        flags = dict(permissions=["activeTab", "scripting", "alarms"],
                     background={"service_worker": "release-worker.js", "type": "module"})
        bundle = archive(manifest("1.3.0", **flags), extras)
        self.assertEqual(updater.manifest_version(manifest("1.2.0")), (1, 2, 0))
        self.assertIn("release-worker.js", updater.inspect_zip(bundle, (1, 3, 0)))
        self.assertEqual(updater.run(self.path, True, MockReleases(bundle,[release("1.3.0", bundle)]))[1][0], (1, 3, 0))
        self.assertEqual(updater.installed_version(self.path), (1, 3, 0))
        for fields in [
            {**flags, "permissions": flags["permissions"] + ["storage"]},
            {**flags, "background": {"service_worker": "probe.js", "type": "module"}},
            {**flags, "background": None},
            {**flags, "host_permissions": ["https://api.github.com/*"]},
        ]:
            with self.assertRaises(updater.UpdateError):
                updater.inspect_zip(archive(manifest("1.3.0", **fields), extras), (1, 3, 0))
        with self.assertRaises(updater.UpdateError):
            updater.inspect_zip(archive(manifest("1.3.0", **flags)), (1, 3, 0))
        with self.assertRaises(updater.UpdateError):
            updater.inspect_zip(archive(manifest("1.2.0", **flags), extras), (1, 2, 0))

    def test_no_reinstall_or_downgrade(self):
        package = archive()
        getter = MockReleases(package, [release("0.9.0", package), release("1.0.0", package)])
        self.assertEqual(updater.run(self.path, True, getter), ((1, 0, 0), None, None))
        self.assertEqual(getter.calls, [updater.RELEASES])
        self.assert_pristine()

    def test_invalid_asset_url_and_partial_release_fail_closed(self):
        package = archive()
        for mutation in ["alternate-url", "missing-asset", "oversize-asset"]:
            with self.subTest(mutation=mutation):
                candidate = release("1.1.0", package)
                if mutation == "alternate-url":
                    candidate["assets"][0]["browser_download_url"] = "https://example.org/evil.zip"
                elif mutation == "missing-asset":
                    candidate["assets"].pop()
                else:
                    candidate["assets"][0]["size"] = updater.ZIP_LIMIT + 1
                getter = MockReleases(package, [candidate])
                with self.assertRaises(updater.UpdateError):
                    updater.run(self.path, True, getter)
                self.assertEqual(getter.calls, [updater.RELEASES])
        self.assert_pristine()

    def test_hash_mismatch_invalid_manifest_and_missing_source_rejected(self):
        for package, sidecar in [
            (archive(), b"0" * 64), (archive(), b"a" * 64 + b" other.zip"),
            (archive(manifest("1.2.0")), None),
            (archive(manifest(permissions=["activeTab", "tabs"])), None),
            (archive(manifest(host_permissions=["https://example.org/*"])), None),
            (archive(manifest(background={"service_worker": "probe.js"})), None),
            (archive(manifest().replace(b'"version": "1.1.0"', b'"version": "1.1.0", "version": "1.1.0"')), None),
            (archive(skipped=["popup.js"]), None),
        ]:
            with self.subTest(sidecar=sidecar):
                with self.assertRaises(updater.UpdateError):
                    updater.run(self.path, True, MockReleases(package, sha_file=sidecar))
                self.assert_pristine()

    def test_unsafe_zip_members_rejected(self):
        link = zipfile.ZipInfo("chrome-observer/link.js")
        link.create_system = 3
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        executable = zipfile.ZipInfo("chrome-observer/exe.js")
        executable.create_system = 3
        executable.external_attr = (stat.S_IFREG | 0o755) << 16
        for name, contents in [
            ("chrome-observer/../escape.js", b"x"),
            ("chrome-observer\\escape.js", b"x"),
            ("/chrome-observer/escape.js", b"x"),
            ("chrome-observer/PuPpY/escape.js", b"x"),
            ("chrome-observer/POPUP.JS", b"x"),
            ("chrome-observer/AUX.js", b"x"),
            ("install.ps1", b"x"),
            (link, b"../probe.js"),
            (executable, b"x"),
            ("chrome-observer/huge.js", b"x" * (updater.FILE_LIMIT + 1)),
        ]:
            with self.subTest(name=name):
                with self.assertRaises(updater.UpdateError):
                    updater.run(self.path, True, MockReleases(archive(extras=[(name, contents)])))
                self.assert_pristine()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            with self.assertRaises(updater.UpdateError):
                updater.inspect_zip(archive(extras=[("chrome-observer/popup.js", b"duplicate")]), (1, 1, 0))

    def test_rollback_and_pre_rename_lock_failures(self):
        replace = updater.os.replace
        for blocked_move in [1, 2]:
            calls = 0

            def fail_nth_move(src, dst):
                nonlocal calls
                calls += 1
                if calls == blocked_move:
                    raise PermissionError("mock Chrome locked a file")
                return replace(src, dst)

            with self.subTest(blocked_move=blocked_move):
                with patch.object(updater.os, "replace", fail_nth_move):
                    with self.assertRaises((PermissionError, updater.UpdateError)):
                        updater.run(self.path, True, MockReleases(archive()))
                self.assert_pristine()

    def test_keyboard_interrupt_before_and_after_each_rename(self):
        replace = updater.os.replace
        for blocked_move in [1, 2]:
            for after_return in [False, True]:
                calls = 0

                def interrupt_nth_move(src, dst):
                    nonlocal calls
                    calls += 1
                    if calls == blocked_move:
                        if after_return:
                            replace(src, dst)
                        raise KeyboardInterrupt()
                    return replace(src, dst)

                with self.subTest(blocked_move=blocked_move, after_return=after_return):
                    with patch.object(updater.os, "replace", interrupt_nth_move):
                        with self.assertRaises((KeyboardInterrupt, updater.UpdateError)):
                            updater.run(self.path, True, MockReleases(archive()))
                    self.assert_pristine()

    def test_failed_rollback_retains_previous_install(self):
        replace = updater.os.replace
        calls = 0

        def fail_install_and_restore(src, dst):
            nonlocal calls
            calls += 1
            if calls in {2, 3}:
                raise PermissionError("mock lock remains")
            return replace(src, dst)

        with patch.object(updater.os, "replace", fail_install_and_restore):
            with self.assertRaisesRegex(updater.UpdateError, "previous installation remains at"):
                updater.run(self.path, True, MockReleases(archive()))
        backups = list(self.parent.glob(".chrome-observer-previous-*/chrome-observer"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(updater.installed_version(backups[0]), (1, 0, 0))
        self.assertFalse(self.path.exists())

    def test_existing_lock_and_symlink_manifest_refused(self):
        lock = self.parent / ".chrome-observer-update.lock"
        lock.mkdir()
        getter = MockReleases(archive())
        with self.assertRaises(updater.UpdateError):
            updater.run(self.path, True, getter)
        self.assertEqual(getter.calls, [])
        lock.rmdir()
        self.assert_pristine()
        source = self.parent / "other.json"
        source.write_bytes(manifest("1.0.0"))
        target = self.path / "manifest.json"
        target.unlink()
        try:
            target.symlink_to(source)
        except (NotImplementedError, OSError):
            self.skipTest("symlinks unavailable")
        with self.assertRaises(updater.UpdateError):
            updater.run(self.path, False, getter)

    def test_redirect_guard(self):
        self.assertTrue(updater.safe_cdn("https://release-assets.githubusercontent.com/a?public=1"))
        for url in ["http://release-assets.githubusercontent.com/a", "https://release-assets.githubusercontent.com.evil.example/a",
                    "https://release-assets.githubusercontent.com@evil.example/a", "https://evil.example/a"]:
            self.assertFalse(updater.safe_cdn(url))
            with self.assertRaises(updater.UpdateError):
                updater.ReleaseRedirects().redirect_request(updater.Request(
                    updater.DOWNLOAD+"chrome-observer-v1.1.0/"+updater.ARCHIVE), None, 302, "", {}, url)
        with self.assertRaises(updater.UpdateError):
            updater.ReleaseRedirects().redirect_request(updater.Request(updater.RELEASES), None, 302, "", {},
                                                        "https://release-assets.githubusercontent.com/a")


if __name__ == "__main__":
    unittest.main()
