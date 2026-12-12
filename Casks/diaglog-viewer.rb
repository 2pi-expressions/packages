# SPDX-FileCopyrightText: 2026 The 2pi Expressions Package Feeds Authors
# SPDX-License-Identifier: Apache-2.0

cask "diaglog-viewer" do
  arch arm: "arm64", intel: "x86_64"
  version "0.1.9.2612100214-beta"
  sha256 arm: "8a0b7eb1e56dc07617c4d718b3728bb034378caa4bbd4ddeb4f450a2f4c3ebaf",
         intel: "ab359ffe3abffb850d87e669bd822bf7b08abe11c0f0c3685085d95cd7acd4f0"
  url "https://github.com/2pi-expressions/diaglog/releases/download/v#{version}/diaglog-viewer-#{version}-portable-macos-#{arch}.zip"
  name "diaglog-viewer"
  desc "Browse diagnostic recordings"
  homepage "https://github.com/2pi-expressions/diaglog"

  app "diaglog-viewer.app"
end
