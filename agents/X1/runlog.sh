#!/bin/bash
# runlog.sh — ejecuta un comando, registra fecha UTC, comando y código de salida
# en agents/X1/commands.log, y devuelve el código de salida del comando.
LOG="/home/z/my-project/download/workspace/agents/X1/commands.log"
TS=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
CWD=$(pwd)
{
  echo "[$TS] cwd=$CWD cmd: $*"
} >> "$LOG"
"$@" 2>&1
RC=$?
echo "[$TS] exit=$RC" >> "$LOG"
exit $RC
