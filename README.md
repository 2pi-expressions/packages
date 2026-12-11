<!--
SPDX-FileCopyrightText: 2026 The 2pi Expressions Package Feeds Authors
SPDX-License-Identifier: Apache-2.0
-->

# 2π Expressions package feeds

The Linux feeds use published release assets from [DiagLog](https://github.com/2pi-expressions/diaglog/releases)
and [Code Humanizer for Java](https://github.com/2pi-expressions/code-humanizer-java/releases).
GitHub Releases holds the package history. The feed site serves signed indexes and redirects downloads
to the corresponding versions. The first deployment is being prepared.

## Set up the feed host

The [Initialize Cloudflare Pages](.github/workflows/initialize-pages.yml) workflow creates a
Direct Upload project named `2pi-expressions-packages` under the supplied Cloudflare account.
Run it from `main` after setting the repository's Actions secrets `CLOUDFLARE_ACCOUNT_ID` and
`CLOUDFLARE_API_TOKEN`. Create the token with **Account → Cloudflare Pages → Edit**, scoped to
the account that will host the feed. [Cloudflare CI setup](https://developers.cloudflare.com/pages/how-to/use-direct-upload-with-continuous-integration/)

The workflow reports the project's `pages.dev` hostname. Test the signed feeds there before
associating `packages.2pi-expressions.com` in the Cloudflare Pages project and updating its DNS
CNAME at Porkbun. [Cloudflare custom subdomains](https://developers.cloudflare.com/pages/configuration/custom-domains/#add-a-custom-subdomain)
