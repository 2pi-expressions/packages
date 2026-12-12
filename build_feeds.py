# SPDX-FileCopyrightText: 2026 The 2pi Expressions Package Feeds Authors
# SPDX-License-Identifier: Apache-2.0

"""Build update feeds from immutable releases of the tools we distribute."""

import argparse
import gzip
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from email.utils import format_datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECTS = {"diaglog": ("diaglog", "diaglog-viewer"), "code-humanizer-java": ("2pih4j",)}
ARCHITECTURES = {
    "x86_64": ("amd64", "x86_64"),
    "arm64": ("arm64", "aarch64"),
}
LINUX_FORMATS = ("deb", "rpm", "pkg.tar.zst")
TAG = re.compile(r"v(\d+\.\d+\.\d+\.\d+)(-beta|-stable)?\Z")


@dataclass(frozen=True)
class Asset:
    project: str
    package: str
    tag: str
    platform: str
    architecture: str
    kind: str
    filename: str
    sha256: str

    @property
    def url(self):
        return f"https://github.com/2pi-expressions/{self.project}/releases/download/{self.tag}/{self.filename}"

    @property
    def archive_path(self):
        return Path("archive", self.project, self.tag, self.filename)

    @property
    def order(self):
        match = TAG.fullmatch(self.tag)
        return tuple(map(int, match[1].split("."))), match[2] != "-beta"


def command(*args, cwd=None, capture=False):
    return subprocess.run(args, cwd=cwd, check=True, stdout=subprocess.PIPE if capture else None).stdout


def release_assets():
    results = []
    for project, packages in PROJECTS.items():
        response = command("gh", "api", f"repos/2pi-expressions/{project}/releases", "--paginate", "--slurp", capture=True)
        for page in json.loads(response):
            for release in page:
                tag = release["tag_name"]
                if release["draft"] or not release["immutable"] or not TAG.fullmatch(tag):
                    continue
                available = {asset["name"]: asset for asset in release["assets"]}
                for package in packages:
                    version = tag[1:]
                    archive = "portable" if package == "diaglog-viewer" else "native"
                    variants = [
                        ("linux", arch, kind, f"{package}-{version}-linux-{arch}.{kind}")
                        for arch in ARCHITECTURES for kind in LINUX_FORMATS
                    ] + [
                        ("macos", arch, "zip", f"{package}-{version}-{archive}-macos-{arch}.zip")
                        for arch in ARCHITECTURES
                    ] + [("windows", "x86_64", "zip", f"{package}-{version}-{archive}-windows-x86_64.zip")]
                    for platform, arch, kind, filename in variants:
                        if filename not in available:
                            continue
                        asset = available[filename]
                        digest = re.fullmatch(r"sha256:([0-9a-f]{64})", asset.get("digest") or "")
                        if not digest or asset["state"] != "uploaded":
                            raise ValueError(f"No published SHA-256 for {project}/{tag}/{filename}")
                        results.append(Asset(project, package, tag, platform, arch, kind, filename, digest[1]))
    return sorted(results, key=lambda asset: (asset.project, asset.filename))


def latest(assets, platform, architecture, kind):
    candidates = [asset for asset in assets if (asset.platform, asset.architecture, asset.kind) ==
                  (platform, architecture, kind)]
    return {
        package: max((asset for asset in candidates if asset.package == package), key=lambda asset: asset.order)
        for packages in PROJECTS.values() for package in packages
    }


def write(path, contents):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(contents, encoding="utf-8")


def fetch(asset, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    command("curl", "--fail", "--silent", "--show-error", "--location", "--proto", "=https", "--proto-redir", "=https",
            "--retry", "3", "--max-time", "300", "--output", destination, asset.url)
    with destination.open("rb") as downloaded:
        checksum = hashlib.file_digest(downloaded, "sha256").hexdigest()
    if checksum != asset.sha256:
        raise ValueError(f"SHA-256 mismatch for {asset.url}")


class Signer:
    def __init__(self, public_key, passphrase_file, site):
        command("gpg", "--batch", "--yes", "--dearmor", "--output", site / "keys/2pi-expressions.gpg", public_key)
        info = command("gpg", "--batch", "--with-colons", "--show-keys", public_key, capture=True).decode()
        self.fingerprint = next(row.split(":")[9] for row in info.splitlines() if row.startswith("fpr:"))
        self.options = ["gpg", "--batch", "--yes", "--pinentry-mode", "loopback", "--passphrase-file", passphrase_file,
                        "--local-user", self.fingerprint, "--digest-algo", "SHA256"]
        self.keyring = site / "keys/2pi-expressions.gpg"

    def sign(self, source, signature, *, clear=False, armor=False):
        signature.parent.mkdir(parents=True, exist_ok=True)
        options = [*self.options, "--armor"] if armor else self.options
        command(*options, "--output", signature, "--clearsign" if clear else "--detach-sign", source)
        command("gpgv", "--keyring", self.keyring, signature, *([] if clear else [source]))


def build_apt(assets, site, scratch, signer, now):
    suite = site / "apt/dists/beta"
    for arch, (debian, _) in ARCHITECTURES.items():
        source = scratch / "deb" / arch
        for asset in assets:
            if asset.kind == "deb" and asset.architecture == arch:
                fetch(asset, source / asset.archive_path)
        index = suite / "main" / f"binary-{debian}"
        index.mkdir(parents=True)
        packages = command("apt-ftparchive", "packages", "archive", cwd=source, capture=True)
        if not packages:
            raise ValueError(f"Empty Debian package index for {debian}")
        (index / "Packages").write_bytes(packages)
        (index / "Packages.gz").write_bytes(gzip.compress(packages, mtime=0))
    release = command(
        "apt-ftparchive", "-o", "APT::FTPArchive::Release::Origin=2pi Expressions",
        "-o", "APT::FTPArchive::Release::Label=2pi Expressions",
        "-o", "APT::FTPArchive::Release::Suite=beta", "-o", "APT::FTPArchive::Release::Codename=beta",
        "-o", "APT::FTPArchive::Release::Architectures=amd64 arm64", "-o", "APT::FTPArchive::Release::Components=main",
        "release", ".", cwd=suite, capture=True,
    )
    valid_until = format_datetime(now + timedelta(days=21), usegmt=True)
    (suite / "Release").write_bytes(f"Valid-Until: {valid_until}\n".encode() + release)
    signer.sign(suite / "Release", suite / "InRelease", clear=True)
    signer.sign(suite / "Release", suite / "Release.gpg", armor=True)


def build_rpm(assets, site, scratch, signer):
    for arch, (_, rpm_arch) in ARCHITECTURES.items():
        source = scratch / "rpm" / arch
        for asset in assets:
            if asset.kind == "rpm" and asset.architecture == arch:
                fetch(asset, source / asset.archive_path)
        target = site / "rpm" / rpm_arch
        target.mkdir(parents=True)
        command("createrepo_c", "--no-database", "--checksum", "sha256", "--outputdir", target, source)
        signer.sign(target / "repodata/repomd.xml", target / "repodata/repomd.xml.asc", armor=True)


def build_arch(assets, site, scratch, signer):
    rules = []
    for arch, (_, package_arch) in ARCHITECTURES.items():
        source = scratch / "arch" / package_arch
        target = site / "arch" / package_arch
        target.mkdir(parents=True)
        for asset in assets:
            if asset.kind == "pkg.tar.zst" and asset.architecture == arch:
                downloaded = source / asset.filename
                signature = source / (asset.filename + ".sig")
                fetch(asset, downloaded)
                signer.sign(downloaded, signature)
                shutil.copyfile(signature, target / signature.name)
                rules.append(f"/arch/{package_arch}/{asset.filename} {asset.url} 302")
        current = latest(assets, "linux", arch, "pkg.tar.zst")
        database = source / "2pi-expressions.db.tar.gz"
        command("repo-add", database, *(source / asset.filename for asset in current.values()))
        shutil.copyfile(database, target / "2pi-expressions.db")
        shutil.copyfile(source / "2pi-expressions.files.tar.gz", target / "2pi-expressions.files")
        for name in ("2pi-expressions.db", "2pi-expressions.files"):
            signer.sign(target / name, target / (name + ".sig"))
    if len(rules) > 2000:
        raise ValueError("Arch package history exceeds the static redirect limit")
    return rules


def publish_git_manifests(assets, output):
    mac_intel = latest(assets, "macos", "x86_64", "zip")
    mac_arm = latest(assets, "macos", "arm64", "zip")
    windows = latest(assets, "windows", "x86_64", "zip")
    descriptions = {"diaglog": "Inspect diagnostic recordings", "diaglog-viewer": "Browse diagnostic recordings",
                    "2pih4j": "Check and repair Java source layout"}
    for package, intel in mac_intel.items():
        arm = mac_arm[package]
        win = windows[package]
        if len({intel.tag, arm.tag, win.tag}) != 1:
            raise ValueError(f"Incomplete desktop release for {package}")
        viewer = package == "diaglog-viewer"
        artifact = f'app "{package}.app"' if viewer else f'binary "{package}/{package}"'
        cask = f'''# SPDX-FileCopyrightText: 2026 The 2pi Expressions Package Feeds Authors
# SPDX-License-Identifier: Apache-2.0

cask "{package}" do
  arch arm: "arm64", intel: "x86_64"
  version "{intel.tag[1:]}"
  sha256 arm: "{arm.sha256}",
         intel: "{intel.sha256}"
  url "{intel.url.replace(intel.tag[1:], '#{version}').replace('x86_64', '#{arch}')}"
  name "{package}"
  desc "{descriptions[package]}"
  homepage "https://github.com/2pi-expressions/{intel.project}"

  {artifact}
end
'''
        write(output / "Casks" / (package + ".rb"), cask)
        manifest = {
            "version": win.tag[1:],
            "description": descriptions[package],
            "homepage": f"https://github.com/2pi-expressions/{win.project}",
            "license": "Apache-2.0",
            "architecture": {"64bit": {"url": win.url, "hash": win.sha256}},
            "extract_dir": package,
            "bin": package + ".exe",
        }
        write(output / "bucket" / (package + ".json"), json.dumps(manifest, indent=4) + "\n")


def build(args):
    assets = release_assets()
    for arch in ARCHITECTURES:
        for kind in LINUX_FORMATS:
            latest(assets, "linux", arch, kind)
    catalog = json.dumps([asdict(asset) for asset in assets], sort_keys=True)
    digest = hashlib.sha256(Path(__file__).read_bytes() + args.public_key.read_bytes() + catalog.encode()).hexdigest()
    now = datetime.now(UTC)
    if args.state.is_file() and not args.force:
        previous = json.loads(args.state.read_text())
        if previous["digest"] == digest and now < datetime.fromisoformat(previous["published_at"]) + timedelta(days=7):
            print("Release assets are unchanged and feed signatures are current.")
            return
    site = args.site.resolve()
    (site / "keys").mkdir(parents=True)
    shutil.copyfile(args.public_key, site / "keys/2pi-expressions.asc")
    signer = Signer(args.public_key, args.passphrase_file, site)
    with tempfile.TemporaryDirectory(prefix="package-feed-") as workspace:
        scratch = Path(workspace)
        build_apt(assets, site, scratch, signer, now)
        build_rpm(assets, site, scratch, signer)
        rules = build_arch(assets, site, scratch, signer)
    for project in PROJECTS:
        destination = f"https://github.com/2pi-expressions/{project}/releases/download/:tag/:file"
        rules.append(f"/apt/archive/{project}/:tag/:file {destination} 302")
        for _, rpm_arch in ARCHITECTURES.values():
            rules.append(f"/rpm/{rpm_arch}/archive/{project}/:tag/:file {destination} 302")
    write(site / "_redirects", "\n".join(rules) + "\n")
    write(site / "_headers", "/*\n  Cache-Control: no-cache\n")
    write(site / "index.html", '<!doctype html>\n<html lang="en">\n<meta charset="utf-8">\n'
          '<title>2π Expressions package feeds</title>\n<h1>2π Expressions package feeds</h1>\n'
          '<p><a href="https://github.com/2pi-expressions/packages">Install and update the tools</a></p>\n')
    publish_git_manifests(assets, args.manifests)
    write(site / "catalog.json", catalog + "\n")
    write(site / "feed-state.json", json.dumps({"digest": digest, "published_at": now.isoformat()}, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", type=Path, required=True)
    parser.add_argument("--manifests", type=Path, required=True)
    parser.add_argument("--passphrase-file", type=Path, required=True)
    parser.add_argument("--public-key", type=Path, default=ROOT / "keys/2pi-expressions.asc")
    parser.add_argument("--state", type=Path, default=ROOT / "feed-state.json")
    parser.add_argument("--force", action="store_true")
    build(parser.parse_args())
