# SPDX-FileCopyrightText: 2026 The 2pi Expressions Package Feeds Authors
# SPDX-License-Identifier: Apache-2.0

cask "diaglog" do
  arch arm: "arm64", intel: "x86_64"
  version "0.1.9.2612100214-beta"
  sha256 arm: "c6d5d9d6de5644cd699668c7911ebc183fa7537a6d78953b40e65f6d6b96c809",
         intel: "96058906afdf265c70877d5cd2f486860ec691ccc95ca5d2aafb9c84e0926491"
  url "https://github.com/2pi-expressions/diaglog/releases/download/v#{version}/diaglog-#{version}-native-macos-#{arch}.zip"
  name "diaglog"
  desc "Inspect diagnostic recordings"
  homepage "https://github.com/2pi-expressions/diaglog"

  binary "diaglog/diaglog"
end
