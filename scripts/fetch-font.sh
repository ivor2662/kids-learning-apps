#!/usr/bin/env bash
# 下載全字庫正楷體（國家發展委員會，政府資料開放授權條款第 1 版）到 fonts/TW-Kai.ttf
# 字型約 32 MB，不放進 Git。
set -euo pipefail
cd "$(dirname "$0")/.."
VER=98.1.0
tmp=$(mktemp -d)
curl -sSL -o "$tmp/twkai.tgz" "https://registry.npmjs.org/@fontpkg/tw-kai/-/tw-kai-${VER}.tgz"
tar xzf "$tmp/twkai.tgz" -C "$tmp"
mkdir -p fonts
cp "$tmp/package/台湾全字库正楷体.ttf" fonts/TW-Kai.ttf
rm -rf "$tmp"
echo "已下載 fonts/TW-Kai.ttf（@fontpkg/tw-kai@${VER}）"
