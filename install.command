#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ ! -d bin/deps/UnityPy ]; then
 /usr/bin/python3 -m pip install --target bin/deps UnityPy==1.25.2
fi
PYTHONPATH="$PWD/bin/deps" /usr/bin/python3 mod.py install
