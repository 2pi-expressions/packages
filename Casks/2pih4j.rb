# SPDX-FileCopyrightText: 2026 The 2pi Expressions Package Feeds Authors
# SPDX-License-Identifier: Apache-2.0

cask "2pih4j" do
  arch arm: "arm64", intel: "x86_64"
  version "0.2.8.2612100214-beta"
  sha256 arm: "94541860f426ee9902ef54a7bc6053cc642f5ad4e68b1c69cce546b8d0474b3b",
         intel: "3c5fcc09127695c128e13885c731fd5277cf5d95e711f3740bd3667b153209f6"
  url "https://github.com/2pi-expressions/code-humanizer-java/releases/download/v#{version}/2pih4j-#{version}-native-macos-#{arch}.zip"
  name "2pih4j"
  desc "Check and repair Java source layout"
  homepage "https://github.com/2pi-expressions/code-humanizer-java"

  binary "2pih4j/2pih4j"
end
