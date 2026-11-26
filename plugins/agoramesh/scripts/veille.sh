# Lanceur des hooks de la veille de l'INBOX (AGENTS.md § 7), en shell POSIX, sans dépendance.
#
# Appelé par les hooks de Claude Code (.claude/settings.json), de Codex hors Windows
# (.codex/hooks.json, champ « command ») et du plugin agoramesh, sous la forme :
#   sh .../veille.sh --ide claude --evenement demarrage|message|lecture|ecriture|fin   (projet)
#   sh .../veille.sh --evenement demarrage|message|lecture|ecriture|fin                (plugin)
#
# Cherche un Python 3.9 ou plus sous les noms python3, python puis py (lanceur Windows), dans
# cet ordre, et lui passe la main avec l'entrée du hook intacte. Un nom qui répond mal (absent,
# trop ancien, faux python3.exe du Microsoft Store) est sauté. Le script lancé est celui qui
# est posé à côté de ce fichier : lancer_veille.py dans le plugin, veille_hook.py sinon.
#
# Si aucun Python ne convient, la panne se voit au lieu d'un silence (AGENTS.md § 6) : avis
# « VEILLE INBOX EN PANNE » au démarrage et à chaque message, et après une lecture de
# 010-INBOX.md ou d'AGENTS.md ; refus de tout outil d'écriture dont l'entrée nomme 010-INBOX.md,
# même un ajout ou un autre fichier qui la cite (dans le doute, c'est non : sans Python, l'ajout
# seul ne peut pas être vérifié). Hors d'un projet AgoraMesh-MD (plugin), rien. Le code de sortie est toujours 0.
# L'arrêt d'urgence, lui, ne dépend pas de Python : tant que STOP.md existe à la racine du projet, tout
# outil d'écriture et toute commande sont refusés ici même (AGENTS.md § 7), et l'avis de panne le dit.
# Les outils externes (MCP) passent par ici aussi : refusés comme les autres quand leur entrée porte un
# chemin ou une commande, laissés sinon (un message au chef de projet doit rester possible).
#
# Copie octet pour octet dans plugins/agoramesh/scripts/ (outils/synchroniser_plugin.py).
# Fins de ligne LF obligatoires : le dépôt garde ses octets (.gitattributes « -text »).

ICI=$(dirname "$0")
evenement=
precedent=
for a in "$@"; do
  [ "$precedent" = "--evenement" ] && evenement=$a
  precedent=$a
done

for p in python3 python py; do
  if "$p" -c 'import sys; sys.exit(sys.version_info < (3, 9))' </dev/null >/dev/null 2>&1; then
    if [ -f "$ICI/lancer_veille.py" ]; then
      exec "$p" -I "$ICI/lancer_veille.py" "$@"
    fi
    exec "$p" -B "$ICI/veille_hook.py" "$@"
  fi
done

# Aucun Python utilisable. Plugin : se taire hors d'un projet AgoraMesh-MD (même critère que
# lancer_veille.py, depuis le dossier courant).
if [ -f "$ICI/lancer_veille.py" ]; then
  d=$(pwd)
  while [ ! -f "$d/100-equipe/010-INBOX.md" ] || [ ! -d "$d/100-equipe/outil-veille-inbox" ]; do
    n=$(dirname "$d")
    [ "$n" = "$d" ] && exit 0
    d=$n
  done
  racine=$d
else
  racine=$ICI/../..
fi

# Outil externe (MCP) sans chemin ni commande dans son entrée : un message au chef de projet, par exemple.
# Il passe toujours, même pendant l'arrêt (même liste de clés que CLES_EXTERNES de veille_hook.py).
message_externe() {
  case "$1" in
    *'"mcp__'*) ;;
    *) return 1 ;;
  esac
  case "$1" in
    *'"command"'*|*'"cmd"'*|*'"script"'*|*'"code"'*|*'"path"'*|*'"paths"'*|*'"file"'*|*'"files"'*|*'"file_path"'*) return 1 ;;
    *'"filepath"'*|*'"filename"'*|*'"source"'*|*'"destination"'*|*'"target"'*|*'"uri"'*|*'"directory"'*|*'"dir"'*) return 1 ;;
  esac
  return 0
}

MOTIF="Python 3.9 ou plus introuvable : ni python3, ni python, ni py"
PANNE="VEILLE INBOX EN PANNE ($MOTIF). État : panne. Le rapport automatique n'a pas pu être établi : lisez 100-equipe/010-INBOX.md vous-même avant toute action (AGENTS.md § 7). Dans le doute, c'est non (AGENTS.md § 6) : ne tenez aucune tâche pour close ni aucun feu vert pour acquis sur la foi de la veille, et signalez la panne au chef de projet. Mode dégradé tant que dure la panne : commencez chaque réponse par « [DÉGRADÉ : veille en panne] », ne faites que du régime L (AGENTS.md § 6), dites ce que vous n'avez pas pu vérifier ; au retour de la veille, relisez AGENTS.md et l'INBOX avant toute autre action."
if [ -e "$racine/STOP.md" ] || [ -L "$racine/STOP.md" ]; then
  ARRET="ARRÊT D'URGENCE : STOP.md existe à la racine du projet (AGENTS.md § 7). Aucune écriture ni commande tant que ce fichier existe ; la lecture reste permise. Dites au chef de projet où vous en êtes et attendez qu'il retire STOP.md lui-même."
  case "$evenement" in
    demarrage|message)
      printf '%s\n' "$ARRET"
      ;;
    ecriture)
      entree=$(cat | tr 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' 'abcdefghijklmnopqrstuvwxyz')
      message_externe "$entree" && exit 0
      printf '%s\n' "{\"hookSpecificOutput\": {\"hookEventName\": \"PreToolUse\", \"permissionDecision\": \"deny\", \"permissionDecisionReason\": \"Refusé par la veille AgoraMesh : $ARRET\"}}"
      exit 0
      ;;
  esac
fi
case "$evenement" in
  demarrage|message)
    printf '%s\n' "$PANNE"
    ;;
  lecture|ecriture)
    entree=$(cat | tr 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' 'abcdefghijklmnopqrstuvwxyz')
    [ "$evenement" = ecriture ] && message_externe "$entree" && exit 0
    case "$evenement:$entree" in
      lecture:*010-inbox.md*|lecture:*agents.md*)
        printf '%s\n' "{\"hookSpecificOutput\": {\"hookEventName\": \"PostToolUse\", \"additionalContext\": \"$PANNE\"}}"
        ;;
      ecriture:*010-inbox.md*)
        printf '%s\n' "{\"hookSpecificOutput\": {\"hookEventName\": \"PreToolUse\", \"permissionDecision\": \"deny\", \"permissionDecisionReason\": \"Refusé par la veille AgoraMesh : le contrôle de 010-INBOX.md (ajout seul, AGENTS.md § 5 et § 7) est en panne ($MOTIF) ; par prudence, toute écriture dont l'entrée nomme 010-INBOX.md est refusée, même un ajout. Installez Python 3.9 ou plus, puis relancez.\"}}"
        ;;
    esac
    ;;
esac
exit 0
