#!/bin/bash
# enregistrer_voix_making_of.sh — enregistre la voix du making-of du Cap Sizun, une prise par scène.
#
# Pour chaque scène : le texte s'affiche, Entrée lance l'enregistrement, Entrée l'arrête.
# Puis : Entrée = scène suivante · r = refaire la prise · e = écouter la prise.
# Les prises vont dans project/making-of/voix/sceneNN.wav ; le texte vient de
# project/making-of/scenes.txt (écrit par generer_making_of_cap_sizun.py).
#
# Usage, dans un terminal (pas dans Claude Code : il faut le micro et le clavier) :
#   bash enregistrer_voix_making_of.sh          toutes les scènes
#   bash enregistrer_voix_making_of.sh 07       une seule scène, pour refaire une prise
# Le micro : celui de macOS par défaut (périphérique avfoundation 0). Pour un autre micro,
#   ffmpeg -f avfoundation -list_devices true -i ""     puis   MICRO=1 bash enregistrer_voix_making_of.sh
# La première fois, macOS demande l'autorisation d'utiliser le micro pour le Terminal.
# Ensuite : poetry run python generer_making_of_cap_sizun.py --voix

set -u
cd "$(dirname "$0")" || exit 1
SCENES="project/making-of/scenes.txt"
VOIX="project/making-of/voix"
MICRO="${MICRO:-0}"
SEULE="${1:-}"

FFMPEG="$(command -v ffmpeg)" || { echo "ffmpeg introuvable : brew install ffmpeg"; exit 1; }
[ -f "$SCENES" ] || { echo "Lance d'abord : poetry run python generer_making_of_cap_sizun.py"; exit 1; }
mkdir -p "$VOIX"

enregistrer() {  # $1 = fichier de sortie
  "$FFMPEG" -loglevel error -y -f avfoundation -i ":$MICRO" -ac 1 -ar 48000 "$1" < /dev/null &
  local pid=$!
  read -r _ < /dev/tty
  kill -INT "$pid" 2>/dev/null
  wait "$pid" 2>/dev/null
}

while IFS=$'\t' read -r num titre texte || [ -n "$num" ]; do
  [ -n "$SEULE" ] && [ "$num" != "$SEULE" ] && continue
  sortie="$VOIX/scene$num.wav"
  while true; do
    clear
    echo "Scène $num — $titre"
    echo
    echo "    $texte"
    echo
    [ -f "$sortie" ] && echo "(une prise existe déjà : elle sera remplacée)"
    printf "Entrée pour ENREGISTRER… "
    read -r _ < /dev/tty
    printf "● enregistrement — lis le texte, puis Entrée pour ARRÊTER "
    enregistrer "$sortie"
    echo
    printf "Entrée = suivante · r = refaire · e = écouter : "
    read -r choix < /dev/tty
    case "$choix" in
      r) continue ;;
      e) afplay "$sortie"; printf "Entrée = suivante · r = refaire : "; read -r choix < /dev/tty
         [ "$choix" = "r" ] && continue; break ;;
      *) break ;;
    esac
  done
done < "$SCENES"

echo
echo "Prises enregistrées dans $VOIX/. Pour assembler la vidéo :"
echo "  poetry run python generer_making_of_cap_sizun.py --voix"
