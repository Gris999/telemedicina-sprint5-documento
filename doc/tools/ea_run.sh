#!/bin/bash
# Ejecuta el script generado dentro de Enterprise Architect (CrossOver) y copia las imágenes.
set -e
W=/Applications/CrossOver.app/Contents/SharedSupport/CrossOver/bin/wine
B="$HOME/Library/Application Support/CrossOver/Bottles/ea-sig/drive_c/telemed"
rm -f "$B"/img/*.png
cd /tmp && "$W" --bottle ea-sig cscript //nologo 'C:\telemed\sprint5.js' 2>&1 | grep -v fixme
DEST="$HOME/repechaje-telemedicina/doc/diagramas/uml"
mkdir -p "$DEST" && cp "$B"/img/*.png "$DEST"/
cp "$B/sprint5.qea" "$DEST/../modelo-sprint5.qea"
echo "Imágenes copiadas a $DEST"
