#!/usr/bin/env bash
# bootstrap.sh — Entrada única para preparar el testbed en Ubuntu o Arch Linux.
#
# Idempotente: puede ejecutarse tantas veces como se quiera.
#
#   ./bootstrap.sh
#   INSTALL_LATEX=0 ./bootstrap.sh
#   INSTALL_LOG=/ruta/install_log.tsv ./bootstrap.sh
#
# Selecciona automáticamente:
#   Ubuntu 22.04 / 24.04+ -> testbed/provision/00_bootstrap.sh
#   Arch Linux             -> testbed/provision/00_bootstrap_arch.sh

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

fail() {
    printf '[bootstrap] ERROR: %s\n' "$*" >&2
    exit 1
}

# ----------------------------------------------------------------
# 1. Detect operating system
if [[ ! -r /etc/os-release ]]; then
    fail "Cannot detect operating system: /etc/os-release is missing or unreadable."
fi

# shellcheck disable=SC1091
source /etc/os-release

DISTRO="${ID:-}"
VERSION="${VERSION_ID:-}"

[[ -n "$DISTRO" ]] || fail "Cannot detect distribution: ID is missing from /etc/os-release."

# ----------------------------------------------------------------
# 2. Select provisioning script
case "$DISTRO" in
    ubuntu)
        [[ -n "$VERSION" ]] || fail "Cannot detect Ubuntu version."

        if [[ "$VERSION" == "22.04" ]] || \
           dpkg --compare-versions "$VERSION" ge "24.04"; then
            SCRIPT="$ROOT/testbed/provision/00_bootstrap.sh"
        else
            fail "Unsupported Ubuntu version: $VERSION (supported: 22.04 and 24.04+)."
        fi
        ;;

    arch)
        SCRIPT="$ROOT/testbed/provision/00_bootstrap_arch.sh"
        ;;

    *)
        fail "Unsupported distribution: $DISTRO${VERSION:+ $VERSION}."
        ;;
esac

# ----------------------------------------------------------------
# 3. Verify selected script
[[ -f "$SCRIPT" ]] || fail "Provisioning script not found: $SCRIPT"

printf '[bootstrap] Distribution: %s %s\n' "$DISTRO" "$VERSION"
printf '[bootstrap] Selected script: %s\n' "${SCRIPT#"$ROOT"/}"

# ----------------------------------------------------------------
# 4. Execute provisioning script
exec bash "$SCRIPT" "$@"
