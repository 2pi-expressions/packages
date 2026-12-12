<!--
SPDX-FileCopyrightText: 2026 The 2pi Expressions Package Feeds Authors
SPDX-License-Identifier: Apache-2.0
-->

# Maintaining the package feeds

GitHub Releases holds the immutable package archives. Cloudflare Pages serves the Linux indexes,
detached signatures, and redirects to those archives. The Homebrew casks and Scoop manifests live
in `Casks/` and `bucket/` on `main`.

[Publish package feeds](../.github/workflows/publish-feeds.yml) checks the release inventory daily
when the repository variable `PACKAGE_FEEDS_ENABLED` is `true`.
It builds after a new matching release and renews the metadata at least weekly. The publication
commit records the verified deployment and updates the desktop manifests. Run the workflow manually
to force a refresh. Install the build inputs listed in the workflow to run `build_feeds.py --help`
and build against a separate GnuPG keyring locally.

[`build_feeds.py`](../build_feeds.py) checks downloaded package bytes against the immutable release
asset digests. `apt-ftparchive`, `createrepo_c`, and `repo-add` produce native indexes. APT indexes
all available versions for each architecture, as does DNF. Pacman's database selects one version
per package and its archive paths preserve older packages and signatures. The Homebrew casks and Scoop
manifests pin the current download checksums.

## Signing and deployment

The repository publishes the [package verification key](../keys/2pi-expressions.asc). Keep its
certification key outside CI. The `PACKAGE_SIGNING_SUBKEY` and `PACKAGE_SIGNING_PASSPHRASE`
Actions repository secrets supply the signing subkey and its passphrase. Do not commit those values.
Import the matching key in a temporary GPG home and specify the passphrase file when testing a local build.

Set `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_API_TOKEN` in the repository's Actions secrets.
The token needs Pages edit access for that account. The [initialization workflow](../.github/workflows/initialize-pages.yml)
provisions the Direct Upload project when it is missing. [Cloudflare CI setup](https://developers.cloudflare.com/pages/how-to/use-direct-upload-with-continuous-integration/)

The `pages.dev` hostname provides a direct way to verify production delivery. To use a custom hostname,
associate it in the Pages project before setting its DNS CNAME to the assigned `pages.dev` hostname.
[Cloudflare custom subdomains](https://developers.cloudflare.com/pages/configuration/custom-domains/#add-a-custom-subdomain)
