#!/bin/sh
# Preuzima slike (i dokumente, uz --fajlovi) sa starog sajta ors.rs. Vidi alati/preuzmi.py.
cd "$(dirname "$0")" && python3 alati/preuzmi.py "$@"
