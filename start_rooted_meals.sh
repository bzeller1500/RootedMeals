#!/bin/sh
# Rooted Meals launcher for macOS and Linux.
# Checks for Python 3.7+ (the only requirement), offers to install it if missing, then starts the server.
cd "$(dirname "$0")" || exit 1

if [ ! -f server.py ]; then
  echo "Cannot find server.py next to this script. Extract the whole folder first."
  exit 1
fi
[ -d images ] || echo "Note: there is no images folder here, so recipe pictures will be blank."

find_python() {
  PY=""
  for c in python3 python; do
    if command -v "$c" >/dev/null 2>&1 &&
       "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 7) else 1)' >/dev/null 2>&1; then
      PY="$c"
      return 0
    fi
  done
  return 1
}

ask() { printf "%s [y/N] " "$1"; read -r reply; case "$reply" in y|Y|yes|YES) return 0 ;; *) return 1 ;; esac; }

if ! find_python; then
  echo
  echo "Python 3.7 or newer was not found. Rooted Meals needs it (nothing else)."
  case "$(uname -s)" in
    Darwin)
      if command -v brew >/dev/null 2>&1; then
        ask "Install Python with Homebrew now?" && brew install python
      else
        echo "Install Python from https://www.python.org/downloads/ and run this again."
        echo "(If macOS just offered to install the Command Line Tools, accept it, then run this again.)"
      fi ;;
    *)
      if command -v apt-get >/dev/null 2>&1;   then CMD="sudo apt-get install -y python3"
      elif command -v dnf >/dev/null 2>&1;     then CMD="sudo dnf install -y python3"
      elif command -v pacman >/dev/null 2>&1;  then CMD="sudo pacman -S --noconfirm python"
      elif command -v zypper >/dev/null 2>&1;  then CMD="sudo zypper install -y python3"
      else CMD=""; fi
      if [ -n "$CMD" ]; then
        ask "Run \"$CMD\" now?" && sh -c "$CMD"
      else
        echo "Install Python 3 with your package manager, or from https://www.python.org/downloads/"
      fi ;;
  esac
  if ! find_python; then
    echo
    echo "Python is still not available. Install it, then run this script again."
    exit 1
  fi
fi

echo "Using Python: $(command -v "$PY") ($("$PY" -c 'import sys; print(sys.version.split()[0])'))"
exec "$PY" server.py
