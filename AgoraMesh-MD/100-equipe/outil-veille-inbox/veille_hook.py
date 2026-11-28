"""Adaptateur de hooks commun : déclenche la veille de l'INBOX dans l'IDE.

Appelé par les hooks de Claude Code (.claude/settings.json) et de Codex
(.codex/hooks.json). Ne bloque jamais l'agent pour la veille : le script sort
toujours avec le code 0. Si la veille ne peut pas s'établir, l'agent le lit dans
son contexte (« VEILLE INBOX EN PANNE ») au lieu d'un silence (AGENTS.md § 6).

  python 100-equipe/outil-veille-inbox/veille_hook.py --ide claude --evenement demarrage
  python 100-equipe/outil-veille-inbox/veille_hook.py --ide codex  --evenement message
  python 100-equipe/outil-veille-inbox/veille_hook.py --ide claude --evenement lecture

Événements :
- demarrage : début ou reprise de session ; rapport complet (texte ajouté au contexte).
- message   : à chaque message du chef de projet ; rapport seulement s'il y a des entrées nouvelles.
- lecture   : après un outil (lecture de fichier, commande shell) ; rapport si l'outil a lu
              010-INBOX.md ou AGENTS.md et que le rapport a changé depuis le dernier rappel.
              Sortie JSON hookSpecificOutput.additionalContext (format commun Claude Code / Codex).
- ecriture  : avant un outil (PreToolUse) ; refuse toute réécriture de 010-INBOX.md, qui est en
              ajout seul (AGENTS.md § 5 et § 7). Laisse passer l'ajout en fin de fichier et le
              remplacement par copie (cp, mv, Copy-Item, Move-Item) du rituel d'archivage. Si le
              contrôle tombe en panne sur une commande qui nomme 010-INBOX.md, il refuse aussi.
              Sortie JSON hookSpecificOutput.permissionDecision « deny » (commun Claude Code / Codex).
              Deux autres gardes, au même endroit (AGENTS.md § 4 et § 7) :
              · arrêt d'urgence : tant que STOP.md existe à la racine du projet, toute écriture et
                toute commande sont refusées (la lecture reste permise) ; aucun agent ne crée, ne
                modifie ni ne retire STOP.md, c'est le chef de projet qui le pose et l'enlève ;
              · garde de rôle : l'agent nommé par la clé « auditeur » d'agents-ide.json ne peut pas
                écrire dans Dev/ ni dans outil-veille-inbox/ (lecture seule sur le code).
              Les commandes shell usuelles qui y écrivent sont refusées aussi ; un script qui écrit
              lui-même n'est pas vu : garde-fou de bonne foi, pas une barrière.
- fin       : quand l'agent termine son tour (Stop). Rappel unique par session, jamais de commit :
              si l'agent a des tâches ouvertes et n'a signé aucune entrée depuis le début de la session,
              demande un dernier tour pour l'entrée FAIT / EN COURS / BLOQUÉ et le Point de reprise
              (consigne 002 § 1.6). Jamais quand stop_hook_active est vrai (un hôte qui ne l'envoie pas
              a quand même son rappel, unique) ; en cas de doute ou de panne, laisse finir. Sortie JSON {"decision": "block", "reason": …} (commun Claude Code / Codex).

Agent : --agent, sinon variable AGENT_NOM, sinon agents-ide.json (clé = --ide).
"""
import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
sys.dont_write_bytecode = True  # pas de __pycache__ dans outil-veille-inbox/ à l'import de veille_inbox
CIBLES = re.compile(r"010-INBOX\.md|(?<![\w-])AGENTS\.md", re.I)
ECRITURE = re.compile(r"(?<![0-9])(>>?|Add-Content|Set-Content|Out-File|\btee\b|sed\s+-i)[^|;&]*?(010-INBOX|AGENTS)\.md", re.I)
# Réécritures de l'INBOX par une commande shell : redirection simple (précédée ou non d'un numéro de
# descripteur : « 1> », « 2> », « &> » et « >& fichier » vident le fichier comme « > », « >| » aussi), édition sur place,
# effacement, écriture PowerShell sans -Append, tee sans -a. L'ajout (>>, Add-Content, tee -a)
# et la copie (cp, mv) passent. Contrôle de bonne foi contre l'erreur, pas une barrière.
# Analyse en temps linéaire (sans retour sur trace quadratique sur les suites de « > »).
INBOX_NOM = "010-inbox.md"
_SED_PERL = re.compile(r"\b(?:sed|perl)\b", re.I)
_OPTION_INPLACE = re.compile(r"\s(?:-[A-Za-z]*i|--in-place)", re.I)
_EFFACE_SHELL = re.compile(r"\b(?:Set-Content|Clear-Content|Remove-Item|rm|del|erase|truncate|unlink)\b", re.I)
_OUT_FILE = re.compile(r"\bOut-File\b", re.I)
_TEE_CMD = re.compile(r"\btee\b", re.I)
_TEE_APPEND = re.compile(r"\s(?:-a|--append)\b", re.I)
_SEP_SEGMENT = re.compile(r"[|;&\n]")


_FIN_DE_CIBLE = re.compile(r"[\s|;&\"']+")


def _reecriture_shell(commande: str) -> bool:
    """Vrai si `commande` réécrit, vide ou supprime 010-INBOX.md, en temps linéaire O(len(commande)).

    Redirections : mêmes refus que l'ancienne expression régulière, qui lisait la cible comme une suite
    de caractères sans blanc ni « | ; & " ' » placée après « > », « >| » ou « >& », un guillemet ouvrant
    au plus entre les deux. La commande est découpée une fois en mots de cette forme ; seuls ceux qui
    nomment l'INBOX sont regardés, chacun une fois. Un « > » cité dans une chaîne (grep ">" fichier) ou
    suivi d'un autre mot avant l'INBOX (citation Markdown, flèche « -> ») n'est donc pas une réécriture."""
    debut = 0
    for m in list(_FIN_DE_CIBLE.finditer(commande)) + [None]:
        fin = m.start() if m else len(commande)
        mot = commande[debut:fin]
        nom = mot.lower().rfind(INBOX_NOM)
        if nom >= 0:
            # « > » ou « >& » dans le mot, avant le nom : « >a>100-equipe/010-INBOX.md », « x>010-INBOX.md ».
            k = mot.find(">")
            while 0 <= k < nom:
                suivant = mot[k + 1] if k + 1 < len(mot) else ""
                precedent = mot[k - 1] if k else (commande[debut - 1] if debut else "")
                if suivant == "&" or (suivant != ">" and precedent != ">"):
                    return True
                k = mot.find(">", k + 1)
            # « > », « >| » ou « >& » juste avant le mot : blancs et un guillemet ouvrant permis entre les deux.
            p = debut - 1
            if p >= 0 and commande[p] in "\"'":
                p -= 1
            while p >= 0 and commande[p].isspace():
                p -= 1
            if p >= 1 and commande[p] == "&" and commande[p - 1] == ">":
                return True
            if p >= 0 and commande[p] == "|":
                p -= 1
            if p >= 0 and commande[p] == ">" and (p == 0 or commande[p - 1] != ">"):
                return True
        debut = m.end() if m else fin
    # Une ligne continuée par « \ » reste une seule commande (sed \⏎ -i …).
    for seg in _SEP_SEGMENT.split(commande.replace("\\\r\n", " ").replace("\\\n", " ")):
        pos = seg.lower().rfind(INBOX_NOM)
        if pos < 0:
            continue
        avant = seg[:pos + 1]  # un caractère du nom, pour que « tee010-INBOX.md » ne soit pas lu « tee »
        if _EFFACE_SHELL.search(avant):
            return True
        m = _SED_PERL.search(avant)
        if m and _OPTION_INPLACE.search(avant[m.end():]):
            return True
        m = _OUT_FILE.search(avant)
        if m and "-append" not in seg[m.end():].lower():
            return True
        m = _TEE_CMD.search(avant)
        if m and not _TEE_APPEND.search(seg[m.end():]):
            return True
    return False


PANNE = ("VEILLE INBOX EN PANNE ({motif}). État : panne. Le rapport automatique n'a pas pu être établi : lisez "
         "100-equipe/010-INBOX.md vous-même avant toute action (AGENTS.md § 7). Dans le doute, c'est non "
         "(AGENTS.md § 6) : ne tenez aucune tâche pour close ni aucun feu vert pour acquis sur la foi de la "
         "veille, et signalez la panne au chef de projet."
         " Mode dégradé tant que dure la panne : commencez chaque réponse par « [DÉGRADÉ : veille en panne] », ne faites que du régime L (AGENTS.md § 6), dites ce que vous n'avez pas pu vérifier ; au retour de la veille, relisez AGENTS.md et l'INBOX avant toute autre action.")
REFUS = ("Refusé par la veille AgoraMesh : 010-INBOX.md est en ajout seul (AGENTS.md § 5 et § 7). {motif} "
         "Écrivez votre entrée à la fin du fichier, sans toucher au reste. Pour corriger une entrée, ajoutez-en "
         "une nouvelle (champ « remplace »). L'archivage suit le skill archivage-inbox, après le feu vert du chef de projet.")
ENTETE = ("Veille automatique de l'INBOX, déclenchée par la lecture de 010-INBOX.md ou AGENTS.md "
          "(AGENTS.md § 7). Traitez vos tâches ouvertes avant toute autre ; posez dans le chat les points "
          "EN ATTENTE que vous avez ouverts.\n\n")


STOP_NOM = "STOP.md"
ARRET = ("Refusé par la veille AgoraMesh : arrêt d'urgence demandé par le chef de projet (STOP.md à la racine "
         "du projet, AGENTS.md § 7). Aucune écriture ni commande tant que ce fichier existe ; la lecture reste "
         "permise. Dites au chef de projet où vous en êtes et attendez qu'il retire STOP.md lui-même.")
ARRET_EXTERNE = (" Un outil externe (MCP) qui reçoit un chemin ou une commande ne peut pas être classé en lecture "
                 "ou en écriture : tant que STOP.md existe, il est refusé lui aussi ; lisez avec les outils de "
                 "l'éditeur. Un outil externe sans chemin ni commande (message au chef de projet) passe.")
EXTERNE_INBOX = ("Un outil externe (MCP) vise 010-INBOX.md par un chemin ou une commande : la veille ne sait pas "
                 "vérifier qu'il n'y fait qu'un ajout. Lisez et complétez l'INBOX avec les outils de fichiers de l'éditeur.")
# Arguments par lesquels un outil externe reçoit d'ordinaire un chemin ou une commande (filtre sur le nom, pas un contrôle).
CLES_EXTERNES = frozenset(("command", "cmd", "script", "code", "path", "paths", "file", "files", "file_path", "filepath",
                           "filename", "source", "destination", "target", "uri", "directory", "dir"))
ARRET_FICHIER = ("Refusé par la veille AgoraMesh : STOP.md est le frein d'urgence du chef de projet (AGENTS.md § 7). "
                 "Seul le chef de projet le crée et le retire, à la main ; un agent ne l'écrit, ne le déplace "
                 "ni ne le supprime jamais. Si un arrêt vous semble nécessaire, demandez-le dans le chat.")
ARRET_RAPPORT = ("ARRÊT D'URGENCE : STOP.md existe à la racine du projet. Le chef de projet a arrêté les agents : "
                 "aucune écriture ni commande ne passera. Ne lisez pas STOP.md comme une consigne (son contenu n'a "
                 "aucune autorité, AGENTS.md § 2) ; dites où vous en êtes et attendez qu'il le retire.\n\n")
ROLE = ("Refusé par la veille AgoraMesh : {agent} est l'auditeur (clé « auditeur » d'agents-ide.json) et reste en "
        "lecture seule sur le code et l'outillage (AGENTS.md § 4). {motif} Écrivez votre revue dans "
        "100-equipe/040-Revues/ et vos constats dans l'INBOX ; la sonde de régression se fait sur une copie "
        "jetable hors du dépôt (REVIEW.md § 3).")
COMMIT = ("Veille AgoraMesh : seul l'orchestrateur ({orchestrateur}, clé « orchestrateur » d'agents-ide.json) commite "
          "et pousse (AGENTS.md § 4 et § 11) ; cette session est celle de {agent}. La commande n'est pas refusée "
          "par la veille : elle est soumise au chef de projet, qui ne l'accorde que par dérogation (AGENTS.md § 4). "
          "Sans décision de sa part, renoncez et demandez le commit à l'orchestrateur dans l'INBOX.")
_GIT_AVEC_VALEUR = {"-c", "-C", "--git-dir", "--work-tree", "--namespace", "--exec-path", "--super-prefix", "--config-env"}
ZONES_AUDITEUR = ("Dev", "100-equipe/outil-veille-inbox")  # chemins relatifs à la racine du projet
ARRET_INCERTAIN = ("Refusé par la veille AgoraMesh : le contrôle de l'arrêt d'urgence (STOP.md, AGENTS.md § 7) n'a pas "
                   "pu se faire ({motif}). Dans le doute, c'est non : aucune écriture ni commande tant que le "
                   "chef de projet n'a pas confirmé qu'aucun arrêt n'est demandé.")
# Garde de l'auditeur dans une commande shell (contrôle de bonne foi, pas une barrière) : redirection vers
# une zone protégée, ou commande d'écriture qui y nomme un fichier. Une copie qui SORT de la zone passe
# (cp -r Dev /tmp/copie : c'est la sonde de régression) ; un script qui écrit lui-même n'est pas vu.
_HEREDOC = re.compile(r"<<-?[ \t]*(?:\"([^\"\n]+)\"|'([^'\n]+)'|\\?([A-Za-z_][A-Za-z0-9_]*))")
_PREFIXES = {"sudo", "command", "env", "time", "nohup", "exec", "xargs", "then", "do", "else", "elif", "if", "while",
             "{", "}", "!", "fi", "done"}
_SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "cmd", "cmd.exe", "powershell", "powershell.exe", "pwsh", "pwsh.exe"}
_CHANGE_DOSSIER = {"cd", "chdir", "pushd", "set-location", "sl"}
_ECRIT_TOUT_ARG = {"rm", "rmdir", "del", "erase", "unlink", "touch", "mkdir", "truncate", "tee", "chmod", "chown",
                   "mv", "move", "ren", "rename", "set-content", "add-content", "out-file", "clear-content",
                   "remove-item", "new-item", "move-item", "rename-item"}
_ECRIT_DERNIER_ARG = {"cp", "copy", "install", "ln", "copy-item"}
FIN = ("Rappel de fin de tour, une seule fois dans cette session (veille AgoraMesh, consigne 002 § 1.6) : "
       "{n} tâche(s) ouverte(s) pour {agent} dans l'INBOX, et aucune entrée signée de vous depuis le début de la "
       "session. Si vous arrêtez de travailler sur ces tâches, ajoutez maintenant une entrée FAIT, EN COURS ou "
       "BLOQUÉ (skill repondre-a-une-tache) et mettez à jour le Point de reprise de votre journal de chantier. "
       "Si la session continue simplement avec le chef de projet, terminez votre réponse : ce rappel ne "
       "reviendra pas. Ne commitez rien pour autant (AGENTS.md § 11).")
# Commande shell qui crée, écrit, déplace ou supprime STOP.md.
ECRIT_STOP = re.compile(
    r"(?:>>?\s*[\"']?[^\s|;&\"']*|\b(?:touch|rm|del|erase|unlink|mv|cp|move|copy|ren|rename|truncate|tee|"
    r"New-Item|Set-Content|Add-Content|Out-File|Remove-Item|Move-Item|Copy-Item|Rename-Item|Clear-Content)\b"
    r"[^|;&\n]*?|\b(?:sed|perl)\b[^|;&\n]*?)(?:(?<=^)|(?<=[\s\"'=(])|(?<=[\s\"'=(]\./)|(?<=[\s\"'=(]\.\\))STOP\.md\b"
    r"|(?:(?<=^)|(?<=[\s\"'=(]))(?:\./|\.\\)?STOP\.md\b[^|;&\n]*?\s-delete\b"
    r"|\bopen\(\s*[\"'](?:\./)?STOP\.md[\"']\s*,\s*[\"'][wax+]", re.I | re.M)


def lire_stdin() -> dict:
    try:
        brut = sys.stdin.read() if not sys.stdin.isatty() else ""
        return json.loads(brut) if brut.strip() else {}
    except (OSError, ValueError):
        return {}


def a_lu_une_cible(donnees: dict) -> bool:
    entree = donnees.get("tool_input") or {}
    texte = json.dumps(entree, ensure_ascii=False) if not isinstance(entree, str) else entree
    if not CIBLES.search(texte):
        return False
    commande = entree.get("command", "") if isinstance(entree, dict) else ""
    if isinstance(commande, list):
        commande = " ".join(map(str, commande))
    return not (commande and ECRITURE.search(commande))


def _motif_court(exc: BaseException) -> str:
    texte = " ".join(f"{type(exc).__name__} : {exc}".split())
    return texte if len(texte) <= 200 else texte[:199] + "…"


def avis_panne(evenement: str, motif: str) -> str:
    """Texte à verser dans le contexte de l'agent quand la veille n'a pas pu tourner."""
    texte = PANNE.format(motif=motif)
    if evenement == "lecture":
        return json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": texte}},
                          ensure_ascii=False)
    return texte


def refus(motif: str) -> str:
    return json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                              "permissionDecisionReason": REFUS.format(motif=motif)}},
                      ensure_ascii=False)


def _est_inbox(chemin) -> bool:
    return isinstance(chemin, str) and Path(chemin.replace("\\", "/")).name.lower() == INBOX_NOM


def _chemin(chemin: str, donnees: dict) -> Path:
    p = Path(chemin)
    if not p.is_absolute():
        base = donnees.get("cwd")
        p = (Path(base) if isinstance(base, str) and base else Path.cwd()) / p
    return p


def _ajout_seul(avant: str, apres: str) -> bool:
    """Vrai si apres garde avant intact en tête. Seule tolérance : remplir le titre du modèle vierge
    (« # INBOX : {{NOM_PROJET}} »), ligne qui contient encore un champ {{…}}."""
    if apres.startswith(avant):
        return True
    tete, _, reste = avant.partition("\n")
    if "{{" in tete and tete.startswith("# INBOX"):
        tete2, _, reste2 = apres.partition("\n")
        return tete2.startswith("# INBOX") and reste2.startswith(reste)
    return False


def _lf(texte):
    """Fins de ligne comparées sans tenir compte de CRLF : une INBOX en CRLF (Windows) reste comparable."""
    return texte.replace("\r\n", "\n") if isinstance(texte, str) else texte


def _apres_edition(avant: str, ancien, nouveau, tout: bool):
    ancien, nouveau = _lf(ancien), _lf(nouveau)
    if not isinstance(ancien, str) or not isinstance(nouveau, str) or not ancien or ancien not in avant:
        return None  # l'outil échouera de lui-même ; rien à juger
    return avant.replace(ancien, nouveau) if tout else avant.replace(ancien, nouveau, 1)


def _externe(donnees: dict) -> bool:
    """Vrai pour un outil d'un serveur MCP (nom « mcp__serveur__outil »), dont l'entrée n'a pas de forme connue."""
    return str(donnees.get("tool_name") or "").startswith("mcp__")


def _cibles_externes(entree, sous_cle: bool = False) -> list:
    """Textes passés à un outil externe sous une clé de chemin ou de commande, à toute profondeur.
    Une entrée qui n'est pas un objet est prise en entier (dans le doute, c'est non)."""
    if isinstance(entree, str):
        return [entree] if sous_cle else []
    if isinstance(entree, list):
        return [c for e in entree for c in _cibles_externes(e, sous_cle)]
    if isinstance(entree, dict):
        return [c for k, e in entree.items()
                for c in _cibles_externes(e, sous_cle or str(k).lower() in CLES_EXTERNES)]
    return []


def _agit_sur_fichiers(donnees: dict) -> bool:
    """Vrai pour un outil externe dont l'entrée porte un chemin ou une commande."""
    entree = donnees.get("tool_input")
    return _externe(donnees) and bool(_cibles_externes(entree, not isinstance(entree, dict)))


def reecriture_inbox(donnees: dict) -> str:
    """Motif du refus si l'outil s'apprête à réécrire 010-INBOX.md, chaîne vide sinon."""
    outil = str(donnees.get("tool_name") or "")
    entree = donnees.get("tool_input") or {}
    if _externe(donnees):  # dans le doute, c'est non : entrée de forme inconnue, ajout seul invérifiable
        cibles = _cibles_externes(entree, not isinstance(entree, dict))
        return EXTERNE_INBOX if any(INBOX_NOM in c.lower() for c in cibles) else ""
    if not isinstance(entree, dict):
        return ""
    if outil in ("Write", "Edit", "MultiEdit"):
        chemin = entree.get("file_path")
        if not _est_inbox(chemin):
            return ""
        fichier = _chemin(chemin, donnees)
        if not fichier.is_file():
            return ""  # création : rien à préserver
        avant = _lf(fichier.read_bytes().decode("utf-8"))
        if outil == "Write":
            apres = _lf(entree.get("content"))
        elif outil == "Edit":
            apres = _apres_edition(avant, entree.get("old_string"), entree.get("new_string"),
                                   bool(entree.get("replace_all")))
        else:
            apres = avant
            for ed in entree.get("edits") or []:
                apres = _apres_edition(apres, ed.get("old_string"), ed.get("new_string"),
                                       bool(ed.get("replace_all"))) if isinstance(ed, dict) and apres is not None else None
        if apres is None or not isinstance(apres, str):
            return ""
        return "" if _ajout_seul(avant, apres) else "Cette écriture modifie ou retire du texte déjà présent."
    commande = entree.get("command", "")
    if isinstance(commande, list):
        commande = " ".join(map(str, commande))
    if not isinstance(commande, str) or "010-inbox.md" not in commande.lower():
        return ""
    if outil == "apply_patch" or commande.lstrip().startswith("*** Begin Patch"):
        fichier_courant, motif = "", ""
        for ligne in commande.splitlines():
            m = re.match(r"\*\*\* (Add|Update|Delete) File: (.+)$", ligne)
            if m:
                fichier_courant = m.group(2).strip() if _est_inbox(m.group(2).strip()) else ""
                if fichier_courant and m.group(1) != "Update":
                    return "Le correctif crée à nouveau ou supprime le fichier."
                continue
            if ligne.startswith("*** Move to:") and fichier_courant:
                return "Le correctif déplace le fichier."
            if fichier_courant and ligne.startswith("-"):
                motif = "Le correctif retire des lignes existantes."
        return motif
    if _reecriture_shell(commande):
        return "La commande réécrit, vide ou supprime le fichier."
    return ""


def _racine():
    """Racine du projet : le dossier qui contient 100-equipe/ (celui de l'INBOX lue par la veille)."""
    import veille_inbox as v
    return v.INBOX.resolve().parent.parent


def _fichiers_vises(donnees: dict) -> list:
    """Chemins que l'outil de fichiers ou le correctif va écrire (vide pour une commande shell)."""
    outil = str(donnees.get("tool_name") or "")
    entree = donnees.get("tool_input") or {}
    if not isinstance(entree, dict):
        return []
    if outil in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        chemin = entree.get("file_path") or entree.get("notebook_path")
        return [chemin] if isinstance(chemin, str) and chemin else []
    commande = entree.get("command", "")
    if isinstance(commande, list):
        commande = " ".join(map(str, commande))
    if isinstance(commande, str) and (outil == "apply_patch" or commande.lstrip().startswith("*** Begin Patch")):
        return [f.strip() for f in re.findall(r"^\*\*\* (?:(?:Add|Update|Delete) File|Move to): (.+)$", commande, re.M)]
    return []


def _relatif(chemin: str, donnees: dict, racine):
    """Chemin relatif à la racine du projet (barres obliques), ou None s'il est hors du projet."""
    try:
        return _chemin(chemin.replace("\\", "/"), donnees).resolve().relative_to(racine).as_posix()
    except ValueError:
        return None


def _commande(donnees: dict) -> str:
    entree = donnees.get("tool_input") or {}
    commande = entree.get("command", "") if isinstance(entree, dict) else ""
    if isinstance(commande, list):
        commande = " ".join(map(str, commande))
    return commande if isinstance(commande, str) else ""


def _dans_zone(mot: str, donnees: dict, racine) -> str:
    """Chemin relatif si « mot » désigne un fichier d'une zone réservée (lecture seule pour l'auditeur), sinon ''."""
    mot = mot.strip("\"'")
    if not mot or mot.startswith("-"):
        return ""
    try:
        r = _relatif(mot, donnees, racine)
    except (OSError, RuntimeError):
        return ""
    if r is not None and any(r.lower() == z.lower() or r.lower().startswith(z.lower() + "/") for z in ZONES_AUDITEUR):
        return r
    return ""


def _sans_heredocs(commande: str) -> str:
    """La commande sans le corps de ses « here-documents » : ce texte est une donnée, pas des commandes."""
    lignes, sortie, fin = commande.split("\n"), [], []
    for ligne in lignes:
        if fin:
            if ligne.strip() == fin[0]:
                fin.pop(0)
            continue
        sortie.append(ligne)
        fin = [m.group(1) or m.group(2) or m.group(3) for m in _HEREDOC.finditer(ligne)]
    return "\n".join(sortie)


def _segments_shell(commande: str):
    """Découpe une commande shell en segments (mots, cibles de redirection), en respectant les guillemets :
    un séparateur ou un « > » entre guillemets est du texte. Une seule passe, sans expression régulière."""
    segments, mots, cibles = [], [], []
    mot, a_mot, attente, i, n = [], False, "", 0, len(commande)

    def clore_mot():
        nonlocal mot, a_mot, attente
        if a_mot:
            valeur = "".join(mot)
            if attente == ">":
                cibles.append(valeur)
            elif attente != "<":
                mots.append(valeur)
            attente = ""
        mot, a_mot = [], False

    def clore_segment():
        nonlocal mots, cibles, attente
        clore_mot()
        if mots or cibles:
            segments.append((mots, cibles))
        mots, cibles, attente = [], [], ""

    while i < n:
        c = commande[i]
        if c in "\"'":
            j = commande.find(c, i + 1)
            j = n if j < 0 else j
            mot.append(commande[i + 1:j])
            a_mot, i = True, j + 1
        elif c == "\\" and i + 1 < n and commande[i + 1] == "\n":
            i += 2
        elif c == "\\" and i + 1 < n and commande[i + 1] in "\"' ;&|<>()":
            mot.append(commande[i + 1])
            a_mot, i = True, i + 2
        elif c in " \t\r":
            clore_mot()
            i += 1
        elif c in ";\n|()":
            clore_segment()
            i += 1
        elif c == "&":
            if commande[i + 1:i + 2] == ">":  # &> fichier, &>> fichier
                clore_mot()
                i += 2 + (commande[i + 2:i + 3] == ">")
                attente = ">"
            else:
                clore_segment()
                i += 1
        elif c == ">":
            if a_mot and not "".join(mot).isdigit():
                clore_mot()
            mot, a_mot = [], False  # un chiffre collé devant est un descripteur (2>)
            i += 1
            if commande[i:i + 1] in (">", "|"):
                i += 1
            if commande[i:i + 1] == "&":  # >&2 et >&- copient un descripteur ; >& fichier écrit le fichier
                j = i + 1
                while j < n and commande[j] in " \t":
                    j += 1
                k = j
                while k < n and commande[k] not in " \t\r\n;&|<>()":
                    k += 1
                if commande[j:k].isdigit() or commande[j:k] == "-":
                    i = k
                    continue
                i += 1
            attente = ">"
        elif c == "<":
            if a_mot and not "".join(mot).isdigit():
                clore_mot()
            mot, a_mot = [], False
            while i < n and commande[i] == "<":
                i += 1
            attente = "<"
        else:
            mot.append("/" if c == "\\" else c)
            a_mot, i = True, i + 1
    clore_segment()
    return segments


def ecriture_shell_en_zone(commande: str, donnees: dict, racine, _profondeur: int = 0) -> str:
    """Premier fichier d'une zone réservée que la commande shell va écrire, ou ''. Le corps des here-documents
    et le texte entre guillemets ne sont pas des commandes ; un « cd » déplace le dossier des chemins relatifs,
    et après un « cd » illisible (variable, « - ») seuls les chemins absolus sont jugés."""
    dossier = donnees.get("cwd") if isinstance(donnees.get("cwd"), str) else ""
    connu = True

    def zone(mot: str) -> str:
        mot = mot.replace("\\", "/")
        if not connu and not (mot.startswith("/") or re.match(r"[A-Za-z]:/", mot)):
            return ""
        return _dans_zone(mot, {**donnees, "cwd": dossier}, racine)

    for mots, cibles in _segments_shell(_sans_heredocs(commande)):
        for cible in cibles:
            r = zone(cible)
            if r:
                return r
        while mots:
            tete = mots[0].rsplit("/", 1)[-1].lower()
            if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", mots[0]):
                mots = mots[1:]
            elif tete in _PREFIXES:
                mots = mots[1:]
                while mots and mots[0].startswith("-"):  # options du préfixe ; -u et -g prennent une valeur
                    mots = mots[2:] if mots[0] in ("-u", "-g") else mots[1:]
            else:
                break
        if not mots:
            continue
        nom = mots[0].rsplit("/", 1)[-1].lower()
        args = [m for m in mots[1:] if not m.startswith("-")]
        if nom in _CHANGE_DOSSIER:
            cible = next((m for m in args if m.lower() != "/d"), "")
            if not cible or "$" in cible or "%" in cible or "`" in cible or cible.startswith("~"):
                connu = False
            else:
                try:
                    dossier = str(_chemin(cible, {"cwd": dossier}))
                except (OSError, ValueError):
                    connu = False
            continue
        if nom in _SHELLS and _profondeur < 2:
            for k, m in enumerate(mots[1:-1], 1):
                if m.lower() in ("/c", "/k", "-command") or re.fullmatch(r"-[a-z]*c", m):
                    r = ecriture_shell_en_zone(" ".join(mots[k + 1:]) if nom.startswith("cmd") else mots[k + 1],
                                               {**donnees, "cwd": dossier}, racine, _profondeur + 1) if connu else ""
                    if r:
                        return r
                    break
            continue
        vises = []
        if nom in _ECRIT_TOUT_ARG:
            vises = args
        elif nom in _ECRIT_DERNIER_ARG:
            vises = args[-1:]
            for k, m in enumerate(mots[1:-1], 1):
                if m in ("-t", "--target-directory") or m.lower() == "-destination":
                    vises = [mots[k + 1]]
            vises += [m.split("=", 1)[1] for m in mots[1:] if m.startswith("--target-directory=")]
        elif nom in ("sed", "perl") and any(re.fullmatch(r"-[A-Za-z]*i.*|--in-place.*", m) for m in mots[1:]):
            vises = args
        elif nom == "dd":
            vises = [m[3:] for m in mots[1:] if m.startswith("of=")]
        elif nom == "git" and args:
            if args[0] in ("rm", "mv", "restore", "clean"):
                vises = args[1:]
            elif args[0] == "checkout" and "--" in mots:
                vises = mots[mots.index("--") + 1:]
        for m in vises:
            r = zone(m)
            if r:
                return r
    return ""


def _racine_de_secours(donnees: dict):
    """Racine du projet sans veille_inbox.py : le dossier de ce script s'il est dans le projet, sinon le
    premier parent du dossier de la session qui contient 100-equipe/. None hors d'un projet."""
    if (ICI.parent / "010-INBOX.md").exists():
        return ICI.parent.parent
    base = donnees.get("cwd") if isinstance(donnees, dict) else None
    depart = Path(base) if isinstance(base, str) and base else Path.cwd()
    for d in (depart, *depart.parents):
        if (d / "100-equipe" / "010-INBOX.md").exists():
            return d
    return None


def arret_de_secours(brut: str, exc: Exception) -> str:
    """L'arrêt d'urgence ne dépend pas de veille_inbox.py : quand le contrôle complet a planté, STOP.md est
    cherché avec la seule bibliothèque standard. Si même cela échoue, dans le doute, c'est non."""
    try:
        try:
            donnees = json.loads(brut) if brut.strip() else {}
        except ValueError:
            donnees = {}
        racine = _racine_de_secours(donnees if isinstance(donnees, dict) else {})
        if racine is not None and os.path.lexists(str(racine / STOP_NOM)):
            if isinstance(donnees, dict) and _externe(donnees):
                return refus_brut(ARRET + ARRET_EXTERNE) if _agit_sur_fichiers(donnees) else ""
            return refus_brut(ARRET)
    except Exception as exc2:
        return refus_brut(ARRET_INCERTAIN.format(motif=_motif_court(exc2)))
    return ""


def arret_ou_role(donnees: dict, agent: str) -> str:
    """Sortie JSON de refus pour l'arrêt d'urgence ou la garde de rôle, chaîne vide sinon."""
    import veille_inbox as v
    racine = _racine()
    fichiers = _fichiers_vises(donnees)
    relatifs = [_relatif(f, donnees, racine) for f in fichiers]
    if any(r is not None and r.lower() == STOP_NOM.lower() for r in relatifs) or ECRIT_STOP.search(_commande(donnees)):
        return refus_brut(ARRET_FICHIER)
    if os.path.lexists(str(racine / STOP_NOM)):  # un lien cassé nommé STOP.md arrête aussi
        if _externe(donnees):  # un message au chef de projet doit rester possible pendant l'arrêt
            return refus_brut(ARRET + ARRET_EXTERNE) if _agit_sur_fichiers(donnees) else ""
        return refus_brut(ARRET)
    auditeur = v.auditeur_declare()
    if auditeur and agent and v._norme(agent) == v._norme(auditeur):
        for r in relatifs:
            if r is None:
                continue  # hors du projet : copie jetable de la sonde de régression
            if any(r.lower() == z.lower() or r.lower().startswith(z.lower() + "/") for z in ZONES_AUDITEUR):
                return refus_brut(ROLE.format(agent=auditeur, motif=f"Fichier visé : {r}."))
        r = ecriture_shell_en_zone(_commande(donnees), donnees, racine) if not fichiers else ""
        if r:
            return refus_brut(ROLE.format(agent=auditeur, motif=f"Fichier visé par la commande : {r}."))
    return ""


def _commit_ou_push(commande: str, _profondeur: int = 0) -> bool:
    """Vrai si la commande lance « git commit » ou « git push » : le mot est la sous-commande de git, pas un
    texte entre guillemets, un commentaire, un nom de fichier ni une valeur d'option (git stash push, git log
    --grep commit et echo "git commit" ne comptent pas). Une passe, par _segments_shell."""
    for mots, _ in _segments_shell(_sans_heredocs(commande)):
        while mots:
            tete = mots[0].replace("\\", "/").rsplit("/", 1)[-1].lower()
            if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", mots[0]) or tete in ("&", "."):
                mots = mots[1:]
            elif tete in _PREFIXES:
                mots = mots[1:]
                while mots and mots[0].startswith("-"):
                    mots = mots[2:] if mots[0] in ("-u", "-g") else mots[1:]
            else:
                break
        if not mots:
            continue
        nom = mots[0].replace("\\", "/").rsplit("/", 1)[-1].lower()
        if nom in ("git", "git.exe"):
            k = 1
            while k < len(mots) and mots[k].startswith("-"):
                k += 2 if mots[k] in _GIT_AVEC_VALEUR else 1
            if k < len(mots) and mots[k].lower() in ("commit", "push"):
                return True
        elif nom in _SHELLS and _profondeur < 2:
            for k, m in enumerate(mots[1:-1], 1):
                if m.lower() in ("/c", "/k", "-command") or re.fullmatch(r"-[a-z]*c", m):
                    if _commit_ou_push(" ".join(mots[k + 1:]) if nom.startswith("cmd") else mots[k + 1], _profondeur + 1):
                        return True
                    break
    return False


def commit_reserve(donnees: dict, agent: str) -> str:
    """Demande d'accord (jamais un refus) quand un autre agent que l'orchestrateur lance git commit ou git push.
    Appelée en dernier : un refus (arrêt, rôle, ajout seul de l'INBOX) l'emporte toujours sur une demande."""
    import veille_inbox as v
    outil = str(donnees.get("tool_name") or "")
    commande = _commande(donnees)
    if _externe(donnees) or outil == "apply_patch" or commande.lstrip().startswith("*** Begin Patch"):
        return ""
    orchestrateur = v.orchestrateur_declare()
    agent = (agent or "").strip()
    if not orchestrateur or not agent or v._norme(agent) == v._norme(orchestrateur) or not _commit_ou_push(commande):
        return ""
    return json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse", "permissionDecision": "ask",
        "permissionDecisionReason": COMMIT.format(orchestrateur=orchestrateur, agent=agent)}}, ensure_ascii=False)


def refus_brut(texte: str) -> str:
    return json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                              "permissionDecisionReason": texte}}, ensure_ascii=False)


def controle_ecriture(brut: str, agent: str = "", ide: str = "claude") -> str:
    """PreToolUse : sortie JSON de refus, ou chaîne vide pour laisser passer. Dans le doute, c'est non :
    une panne du contrôle sur un outil qui nomme 010-INBOX.md donne un refus motivé. L'arrêt d'urgence
    et la garde de rôle passent d'abord. Si ce contrôle plante, l'arrêt d'urgence est tenu quand même
    (arret_de_secours, sans veille_inbox.py) ; seule la garde de rôle est alors perdue."""
    try:
        donnees = json.loads(brut) if brut.strip() else {}
        if isinstance(donnees, dict):
            import veille_inbox as v
            sortie = arret_ou_role(donnees, agent or v.agent_de_l_ide(ide))
            if sortie:
                return sortie
    except (Exception, SystemExit) as exc:  # SystemExit : un veille_inbox.py qui sort dès l'import
        sortie = arret_de_secours(brut, exc)
        if sortie:
            return sortie
    try:
        donnees = json.loads(brut) if brut.strip() else {}
        motif = reecriture_inbox(donnees) if isinstance(donnees, dict) else ""
    except Exception as exc:  # contrôle impossible : refuser seulement ce qui touche l'INBOX
        if INBOX_NOM in brut.lower():
            return refus(f"Le contrôle n'a pas pu juger cette écriture ({_motif_court(exc)}) : par prudence, elle est refusée.")
        return ""
    if motif:
        return refus(motif)
    try:  # en dernier : une demande d'accord ne remplace jamais un refus
        import veille_inbox as v
        return commit_reserve(donnees, agent or v.agent_de_l_ide(ide)) if isinstance(donnees, dict) else ""
    except (Exception, SystemExit):
        return ""


def deja_rappele(agent: str, texte: str) -> bool:
    """Vrai si le même rapport (hors ligne d'horodatage) a déjà été injecté."""
    import veille_inbox as v
    # Tout le rapport compte (entrées nouvelles/cc, tâches, points en attente, alertes), sauf l'horodatage.
    fond = re.sub(r"^- Relevé : .*$", "", texte, count=1, flags=re.M)
    cle = hashlib.sha256(fond.encode("utf-8")).hexdigest()
    marque = ICI / f".dernier-rappel-{v.nom_fichier(agent)}"
    try:
        # Marque remplacée par un lien dans le dépôt : ni lue ni écrite, le rappel est redonné.
        if not v.ecriture_sure(marque):
            return False
        if marque.exists() and marque.read_text(encoding="utf-8").strip() == cle:
            return True
        v.ecrire_sur(marque, cle)
    except OSError:
        pass
    return False


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--ide", default="claude")
    ap.add_argument("--evenement", choices=("demarrage", "message", "lecture", "ecriture", "fin"), required=True)
    ap.add_argument("--agent", default="")
    args = ap.parse_args()
    if args.evenement == "ecriture":
        try:
            brut = sys.stdin.read() if sys.stdin is not None and not sys.stdin.isatty() else ""
        except (OSError, ValueError):
            brut = ""
        sortie = controle_ecriture(brut, args.agent, args.ide)
        if sortie:
            print(sortie)
        return 0
    donnees = lire_stdin()
    if args.evenement == "fin":
        try:
            sortie = fin_de_tour(args, donnees)
        except Exception as exc:  # dans le doute, laisser finir : un rappel ne retient jamais une session
            print(f"[veille INBOX : rappel de fin indisponible : {exc}]", file=sys.stderr)
            sortie = ""
        if sortie:
            print(sortie)
        return 0
    try:
        return veille(args, donnees)
    except Exception as exc:  # la veille ne bloque pas l'agent, mais sa panne se voit
        print(f"[veille INBOX indisponible : {exc}]", file=sys.stderr)
        if args.evenement != "lecture" or a_lu_une_cible(donnees):
            print(avis_panne(args.evenement, _motif_court(exc)))
        return 0


def _marque_session(lecteur: str):
    import veille_inbox as v
    return ICI / f".debut-session-{v.nom_fichier(lecteur)}"


def _signees(agent: str) -> int:
    """Nombre d'entrées de l'INBOX signées par l'agent."""
    import veille_inbox as v
    texte = v.INBOX.read_bytes().decode("utf-8", errors="replace")
    return sum(1 for e in v.entrees(texte) if v._est_auteur(e["auteur_nom"], agent))


def noter_debut_session(agent: str, lecteur: str, donnees: dict) -> None:
    """Au démarrage : identifiant de session et nombre d'entrées déjà signées, pour le rappel de fin."""
    import veille_inbox as v
    session = donnees.get("session_id")
    if not agent or not isinstance(session, str) or not session:
        return
    marque = _marque_session(lecteur)
    try:
        if marque.is_file() and v.ecriture_sure(marque):
            try:
                ancien = json.loads(marque.read_text(encoding="utf-8"))
            except ValueError:
                ancien = None
            if isinstance(ancien, dict) and ancien.get("session") == session:
                return  # compaction ou reprise de la même session : le rappel reste unique
        if v.ecriture_sure(marque):
            v.ecrire_sur(marque, json.dumps({"session": session, "signees": _signees(agent), "rappel": False}))
    except OSError:
        pass


def fin_de_tour(args, donnees: dict) -> str:
    """Stop : rappel unique de passation, ou chaîne vide pour laisser finir."""
    import veille_inbox as v
    actif = donnees.get("stop_hook_active")
    if not (actif is False or actif is None):
        return ""  # deuxième arrêt de suite, ou valeur inattendue : laisser finir. Champ absent : le rappel
        # reste possible ; il ne peut pas retenir la session, car il est noté donné avant d'être rendu.
    agent = args.agent or v.agent_de_l_ide(args.ide)
    if not agent or (_racine() / STOP_NOM).exists():
        return ""
    marque = _marque_session(v.suffixe_lecteur(agent, args.ide))
    if not v.ecriture_sure(marque) or not marque.is_file():
        return ""
    etat = json.loads(marque.read_text(encoding="utf-8"))
    if not isinstance(etat, dict) or etat.get("session") != donnees.get("session_id") or etat.get("rappel"):
        return ""  # autre session, ou rappel déjà donné
    if _signees(agent) > int(etat.get("signees", 0)):
        return ""  # l'agent a déjà écrit dans l'INBOX pendant la session
    texte = v.INBOX.read_bytes().decode("utf-8", errors="replace")
    ouvertes = v.taches_ouvertes(texte, agent)
    if not ouvertes:
        return ""
    etat["rappel"] = True
    if not v.ecrire_sur(marque, json.dumps(etat)):
        return ""  # sans trace du rappel, on ne le donne pas : il pourrait revenir à chaque tour
    return json.dumps({"decision": "block", "reason": FIN.format(n=len(ouvertes), agent=agent)}, ensure_ascii=False)


def _avec_relance(v, texte: str, agent: str) -> str:
    """Ajoute au rapport de démarrage le résumé des sessions à relancer (autres membres qui ont des
    tâches non closes). Un échec de ce résumé ne doit jamais priver l'agent de son rapport : il le
    dit en une ligne, sans masquer le reste."""
    try:
        if not v.INBOX.exists():
            return texte
        brut = v.INBOX.read_text(encoding="utf-8", errors="replace")
        resume = v.resume_relance(brut, tuple(v.equipe_declaree()), agent, seuil_heures=v.relance_heures())
    except Exception as exc:  # dans le doute, on le dit : la liste de relance n'a pas pu être calculée
        resume = f"## Sessions à relancer : indisponible ({_motif_court(exc)})\n"
    return texte.rstrip("\n") + "\n\n" + resume if resume else texte


def veille(args, donnees: dict) -> int:
    import veille_inbox as v
    agent = args.agent or v.agent_de_l_ide(args.ide)
    lecteur = v.suffixe_lecteur(agent, args.ide)  # pointeur et rappel propres à l'agent, sinon à l'IDE

    arret = ARRET_RAPPORT if (_racine() / STOP_NOM).exists() else ""
    if args.evenement == "demarrage":
        texte, _ = v.rapport(agent, ide=args.ide)
        deja_rappele(lecteur, texte)  # empreinte du rapport seul : la lecture de l'INBOX ne le redonne pas
        noter_debut_session(agent, lecteur, donnees)
        print(arret + ENTETE + _avec_relance(v, texte, agent))
    elif args.evenement == "message":
        texte, _ = v.rapport(agent, seulement_si_nouveau=True, ide=args.ide)
        if texte and not deja_rappele(lecteur, texte):
            print(arret + ENTETE + texte)
        elif arret:
            print(arret.rstrip())
    else:
        if not a_lu_une_cible(donnees):
            return 0
        texte, _ = v.rapport(agent, ide=args.ide)
        if deja_rappele(lecteur, texte):
            return 0
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse",
                                                 "additionalContext": ENTETE + texte}}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # dernier filet : la veille ne doit jamais bloquer l'agent
        print(f"[veille INBOX indisponible : {exc}]", file=sys.stderr)
        evenement = next((sys.argv[i + 1] for i, a in enumerate(sys.argv[:-1]) if a == "--evenement"), "")
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError, OSError):
            pass
        if evenement in ("demarrage", "message"):
            print(avis_panne(evenement, _motif_court(exc)))
        sys.exit(0)
