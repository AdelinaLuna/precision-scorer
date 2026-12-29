#!/usr/bin/env bash
# PROTOTYPE: fetch ONNX Runtime and make target/linux and target/windows, each a folder that runs on its own.
#   ./package.sh [linux|windows]    default: both
# Windows is built from Linux and needs: rustup target add x86_64-pc-windows-gnu; sudo apt install gcc-mingw-w64-x86-64
set -euo pipefail
cd "$(dirname "$0")"
version=1.32.0
out="${CARGO_TARGET_DIR:-target}"
runtime=target/onnxruntime
mkdir -p "$runtime"

fetch() { # archive name, file inside it, name to give it
    [ -f "$runtime/$3" ] && return
    curl -fsSL -o "$runtime/$1" "https://github.com/microsoft/onnxruntime/releases/download/v$version/$1"
    case $1 in
        *.zip) python3 -c 'import sys, zipfile; sys.stdout.buffer.write(zipfile.ZipFile(sys.argv[1]).read(sys.argv[2]))' "$runtime/$1" "$2" > "$runtime/$3.part" ;;
        *) tar -xzOf "$runtime/$1" "$2" > "$runtime/$3.part" ;;
    esac
    mv "$runtime/$3.part" "$runtime/$3"
    rm "$runtime/$1"
}

package() { # folder, built program, library
    mkdir -p "target/$1"
    cp "$2" "$runtime/$3" model.onnx "target/$1/"
    cp -r ../testdata/one-shot/. "target/$1/photos"
    echo "made target/$1"
}

if [ "${1:-linux}" = linux ]; then
    fetch "onnxruntime-linux-x64-$version.tgz" "onnxruntime-linux-x64-$version/lib/libonnxruntime.so.$version" libonnxruntime.so
    cargo build --release
    package linux "$out/release/yolo-egui-prototype" libonnxruntime.so
fi
if [ "${1:-windows}" = windows ]; then
    fetch "onnxruntime-win-x64-$version.zip" "onnxruntime-win-x64-$version/lib/onnxruntime.dll" onnxruntime.dll
    cargo build --release --target x86_64-pc-windows-gnu
    package windows "$out/x86_64-pc-windows-gnu/release/yolo-egui-prototype.exe" onnxruntime.dll
fi
