#!/bin/sh
# Tuxo Vikings indito - hasznalat: ./tuxovikings.sh [--mute] [--lang hu|en]
cd "$(dirname "$0")" && exec python3 -m tuxovikings "$@"
