<!--
SPDX-FileCopyrightText: 2026 The 2pi Expressions Package Feeds Authors
SPDX-License-Identifier: Apache-2.0
-->

# 2π Expressions package feeds

Add a feed once to install and update DiagLog (`diaglog`), its desktop viewer (`diaglog-viewer`),
or Code Humanizer for Java (`2pih4j`) with your usual package manager. These feeds currently include
beta releases. The Linux packages are available for x86-64 and ARM64 and require glibc 2.35 or newer.
The viewer also needs a graphical Linux session with GTK 3.

[Debian and Ubuntu](#debian-and-ubuntu) · [Fedora](#fedora) · [Arch Linux](#arch-linux) ·
[macOS](#macos) · [Windows](#windows) · [Earlier releases](#earlier-releases)

## Debian and Ubuntu

Download the feed key and compare the displayed fingerprint with `2CCC 7295 206D B8D4 3438 DC66 9E1D 19A7 98A0 82D5`.
Then add the source with a keyring dedicated to this feed.

```sh
curl -fsSLO https://2pi-expressions-packages.pages.dev/keys/2pi-expressions.gpg
gpg --show-keys --fingerprint 2pi-expressions.gpg
sudo install -D -m 0644 2pi-expressions.gpg /etc/apt/keyrings/2pi-expressions.gpg
echo 'deb [signed-by=/etc/apt/keyrings/2pi-expressions.gpg] https://2pi-expressions-packages.pages.dev/apt beta main' |
  sudo tee /etc/apt/sources.list.d/2pi-expressions.list
sudo apt update
sudo apt install diaglog diaglog-viewer 2pih4j
```

Choose the package names you want on the install line. Subsequent `sudo apt update` and `sudo apt upgrade`
include updates from this feed. [APT repository authentication](https://manpages.debian.org/apt-secure)

## Fedora

Download the key and verify the same fingerprint as above. The repository configuration enables signature
checking on the metadata, which contains the checksums of the original release RPMs. If DNF prompts
to import the signing subkey, its fingerprint is `983E 5CEF A24F 6CDD B366 5A42 021E 86F1 F166 7E3A`.

```sh
curl -fsSLO https://2pi-expressions-packages.pages.dev/keys/2pi-expressions.asc
gpg --show-keys --fingerprint 2pi-expressions.asc
sudo install -D -m 0644 2pi-expressions.asc /etc/pki/rpm-gpg/RPM-GPG-KEY-2pi-expressions
sudo tee /etc/yum.repos.d/2pi-expressions.repo >/dev/null <<'EOF'
[2pi-expressions]
name=2pi Expressions beta
baseurl=https://2pi-expressions-packages.pages.dev/rpm/$basearch/
enabled=1
gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-2pi-expressions
gpgcheck=0
repo_gpgcheck=1
EOF
sudo dnf install diaglog diaglog-viewer 2pih4j
```

Use `sudo dnf upgrade --refresh` to include updates. The `gpgcheck` setting applies to the package-level
signature of each RPM. This feed authenticates the original RPMs through the signed metadata and its
checksums. [DNF signature settings](https://dnf5.readthedocs.io/en/latest/dnf5.conf.5.html#repo-gpgcheck)

## Arch Linux

Download the key, verify its fingerprint, then add it to pacman's keyring and sign it locally to trust it.

```sh
curl -fsSLO https://2pi-expressions-packages.pages.dev/keys/2pi-expressions.asc
gpg --show-keys --fingerprint 2pi-expressions.asc
sudo pacman-key --add 2pi-expressions.asc
sudo pacman-key --lsign-key 2CCC7295206DB8D43438DC669E1D19A798A082D5
```

Add this stanza to `/etc/pacman.conf`.

```ini
[2pi-expressions]
SigLevel = Required
Server = https://2pi-expressions-packages.pages.dev/arch/$arch
```

Run `sudo pacman -Syu diaglog diaglog-viewer 2pih4j`, listing the tools you want. Subsequent
`sudo pacman -Syu` runs include updates from the feed. [Pacman signature settings](https://man.archlinux.org/man/pacman.conf.5#PACKAGE_AND_DATABASE_SIGNATURE_CHECKING)

## macOS

With Homebrew, add the tap from this repository. The casks select the download for an Intel or Apple Silicon Mac.

```sh
brew tap 2pi-expressions/tools https://github.com/2pi-expressions/packages
brew install --cask 2pi-expressions/tools/diaglog 2pi-expressions/tools/diaglog-viewer 2pi-expressions/tools/2pih4j
```

Run `brew update` and `brew upgrade --cask` to pick up new versions. To open the
[sample log](https://github.com/2pi-expressions/diaglog/blob/main/examples/compact-import/log/message-first.log)
in the installed viewer, save it as `message-first.log` and run
`open -n -a diaglog-viewer --args "$PWD/message-first.log"` from the directory containing it.
[Homebrew taps](https://docs.brew.sh/Taps)

## Windows

From PowerShell with Scoop installed on x86-64 Windows, add the bucket and select the tools to install.

```powershell
scoop bucket add twopi https://github.com/2pi-expressions/packages
scoop install twopi/diaglog twopi/diaglog-viewer twopi/2pih4j
scoop update
scoop update diaglog diaglog-viewer 2pih4j
```

The packages use Scoop's per-user installation. When starting `diaglog-viewer`, pass the path of a
recording. [Scoop buckets](https://github.com/ScoopInstaller/Scoop/wiki/Buckets)

## Earlier releases

APT lists retained versions with `apt list --all-versions diaglog` and selects an exact version with
`sudo apt install diaglog=VERSION`. DNF can list the retained RPM versions with `dnf --showduplicates list diaglog`.
For Arch, the sync database tracks the current version. Older packages and their detached signatures are
available under the same `/arch/ARCH/` directory by filename.

The original Linux packages and portable downloads remain in the [DiagLog releases](https://github.com/2pi-expressions/diaglog/releases)
and [Java Humanizer releases](https://github.com/2pi-expressions/code-humanizer-java/releases). For manual
installation, see the [DiagLog guide](https://github.com/2pi-expressions/diaglog/blob/main/docs/users/distributions.md)
or the [Java Humanizer guide](https://github.com/2pi-expressions/code-humanizer-java/blob/main/docs/installation.md).

[Maintaining the feeds](docs/maintaining-feeds.md)
