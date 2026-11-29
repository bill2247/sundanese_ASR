#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd -- "$SCRIPT_DIR/../.." && pwd)"
PYTHON_BIN="${PYTHON_BIN:-python3.12}"
VENV_DIR="${VENV_DIR:-$REPO_ROOT/.venv}"
ALLOW_MODEL_DOWNLOAD="${ALLOW_MODEL_DOWNLOAD:-1}"

if [[ "$VENV_DIR" != /* ]]; then
  VENV_DIR="$REPO_ROOT/$VENV_DIR"
fi

if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
  printf 'Python interpreter not found: %s\n' "$PYTHON_BIN" >&2
  printf 'Install Python 3.12 or set PYTHON_BIN to a Python 3.12 executable.\n' >&2
  exit 1
fi

if [[ ! -x "$VENV_DIR/bin/python" ]]; then
  echo "Creating virtual environment: $VENV_DIR"
  "$PYTHON_BIN" -m venv "$VENV_DIR"
fi

if ! "$VENV_DIR/bin/python" -c 'import sys; sys.exit(sys.version_info[:2] != (3, 12))'; then
  printf 'The virtual environment must use Python 3.12: %s\n' "$VENV_DIR" >&2
  printf 'Set VENV_DIR to a new path or recreate that environment with Python 3.12.\n' >&2
  exit 1
fi

echo "Installing fine-tuning dependencies"
"$VENV_DIR/bin/python" -m pip install --disable-pip-version-check -r "$REPO_ROOT/requirements-fine-tuning.txt"

RUN_ARGS=(--execute)
case "${ALLOW_MODEL_DOWNLOAD,,}" in
  1|true|yes|on)
    RUN_ARGS+=(--allow-model-download)
    echo "Model download enabled if the checkpoint is not cached."
    ;;
  0|false|no|off)
    echo "Model download disabled; the checkpoint must already be cached."
    ;;
  *)
    printf 'ALLOW_MODEL_DOWNLOAD must be 1/0, true/false, yes/no, or on/off.\n' >&2
    exit 2
    ;;
esac

cd "$REPO_ROOT"
echo "Running E4 data quantity experiment"
exec "$VENV_DIR/bin/python" -m experiments.data_quantity.run "${RUN_ARGS[@]}" "$@"
