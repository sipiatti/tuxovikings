#!/bin/sh
# Build the Debian package of Tuxo Vikings with plain dpkg-deb (no sudo needed).
#   packaging/build_deb.sh [OUTPUT_DIR]   (default: ./dist)
set -eu

MAINTAINER="Siposs Attila <sipiatti@users.noreply.github.com>"

HERE=$(cd "$(dirname "$0")" && pwd)
SRC=$(cd "$HERE/.." && pwd)
OUTDIR="$SRC/dist"
if [ $# -ge 1 ] && [ -n "$1" ]; then
    OUTDIR="$1"
fi
mkdir -p "$OUTDIR"
OUT=$(cd "$OUTDIR" && pwd)
VERSION=$(sed -n 's/^__version__ = "\(.*\)"/\1/p' "$SRC/tuxovikings/__init__.py")
PKG=tuxovikings
DEB="$OUT/$PKG"_"$VERSION"_all.deb

ROOT=$(mktemp -d)
trap 'rm -rf "$ROOT"' EXIT INT TERM
umask 022

# ---- program files ----
install -d "$ROOT/usr/share/$PKG/$PKG"
( cd "$SRC" && find "$PKG" -type f \
    ! -path '*/__pycache__/*' ! -name '*.pyc' ! -name '*.pyo' -print ) | sort |
while read -r f; do
    install -D -m 0644 "$SRC/$f" "$ROOT/usr/share/$PKG/$f"
done

# ---- launcher ----
install -d "$ROOT/usr/bin"
cat <<'LAUNCH' > "$ROOT/usr/bin/$PKG"
#!/bin/sh
PYTHONPATH=/usr/share/tuxovikings exec python3 -m tuxovikings "$@"
LAUNCH
chmod 0755 "$ROOT/usr/bin/$PKG"

# ---- desktop entry & icon ----
install -d "$ROOT/usr/share/applications" "$ROOT/usr/share/icons/hicolor/256x256/apps"
cat <<'DESK' > "$ROOT/usr/share/applications/$PKG.desktop"
[Desktop Entry]
Type=Application
Name=Tuxo Vikings
Comment=Co-op puzzle platformer with three Viking penguins (3 Episodes, 15 Levels)
Comment[hu]=Kooperatív fejtörő-platformjáték három viking pingvinnel (3 epizód, 15 pálya)
Exec=tuxovikings
Icon=tuxovikings
Terminal=false
Categories=Game;ArcadeGame;LogicGame;
Keywords=platformer;puzzle;penguin;tuxo;vikings;coop;
DESK
chmod 0644 "$ROOT/usr/share/applications/$PKG.desktop"
install -m 0644 "$HERE/tuxovikings.png" "$ROOT/usr/share/icons/hicolor/256x256/apps/$PKG.png"

# ---- copyright & docs ----
DOC="$ROOT/usr/share/doc/$PKG"
install -d "$DOC"
{
    echo "Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/"
    echo "Upstream-Name: Tuxo Vikings"
    echo "Source: https://github.com/sipiatti/tuxovikings"
    echo ""
    echo "Files: *"
    echo "Copyright: 2026 Siposs Attila"
    echo "License: MIT"
    sed 's/^/ /; s/^ $/ ./' "$SRC/LICENSE"
    echo ""
    echo "Files: tuxovikings/assets/fonts/*"
    echo "Copyright: The Baloo Project Authors"
    echo "License: OFL-1.1"
    sed 's/^/ /; s/^ $/ ./' "$SRC/tuxovikings/assets/fonts/OFL.txt"
} > "$DOC/copyright"
install -m 0644 "$SRC/README.md" "$DOC/README.md"
chmod 0644 "$DOC/copyright" "$DOC/README.md"

# ---- DEBIAN control ----
install -d -m 0755 "$ROOT/DEBIAN"
SIZE=$(du -sk --exclude=DEBIAN "$ROOT" | cut -f1)
cat <<CTRL > "$ROOT/DEBIAN/control"
Package: $PKG
Version: $VERSION
Section: games
Priority: optional
Architecture: all
Depends: python3, python3-pygame, python3-numpy
Installed-Size: $SIZE
Maintainer: $MAINTAINER
Homepage: https://github.com/sipiatti/tuxovikings
Description: Co-op puzzle platformer with three Viking penguins
 Tuxo Vikings is a side-view, tile-based co-op puzzle platformer in the
 Tuxo universe. Switch between three penguin heroes with different
 abilities - Flash the speedy jumper, Blade the warrior and Buckler the
 shield bearer - and solve puzzles together across three episodes
 (Training Fjord, Crystal Ice Mine, Volcanic Citadel, 15 levels).
 A level is complete only when all three penguins reach the exit.
CTRL
( cd "$ROOT" && find usr -type f -print0 | sort -z | xargs -0 md5sum ) > "$ROOT/DEBIAN/md5sums"
chmod 0644 "$ROOT/DEBIAN/control" "$ROOT/DEBIAN/md5sums"
find "$ROOT" -type d -exec chmod 0755 {} +

dpkg-deb --root-owner-group --build "$ROOT" "$DEB"
echo "$DEB"
