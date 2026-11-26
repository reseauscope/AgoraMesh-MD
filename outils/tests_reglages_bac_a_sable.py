"""Les réglages livrés avec le modèle n'affaiblissent jamais le bac à sable des agents.

Le bac à sable de Claude Code (bâti sur sandbox-runtime d'Anthropic) et celui de Codex se règlent
par fichier. Un réglage de projet partagé est écrit par n'importe quel contributeur, et
sandbox-runtime le dit lui-même : une option qui élargit le bac à sable ne doit venir que des
réglages de l'utilisateur, jamais d'un fichier du dépôt, sinon un projet s'ouvre lui-même ses
permissions. Ce test vérifie que les fichiers de réglages livrés (`.claude/settings.json` du
modèle, `.codex/config.toml` s'il existe, réglages du plugin) ne contiennent, sous `sandbox`, que
des clés qui resserrent : activer, refuser de démarrer sans bac à sable, interdire la reprise hors
bac à sable, refuser lectures, écritures ou domaines. Toute autre clé (domaines permis, écritures
permises, commandes exclues, modes affaiblis…) se règle sur le poste, dans
`~/.claude/settings.json` ou `.claude/settings.local.json` (LISEZ-MOI.md, § Confiner les agents).

  python -B outils/tests_reglages_bac_a_sable.py
"""
import importlib.util
import json
import re
import sys
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
MODELE = RACINE / "AgoraMesh-MD"
REGLAGES_CLAUDE = (
    MODELE / ".claude" / "settings.json",
    RACINE / ".claude" / "settings.json",
    RACINE / "plugins" / "agoramesh" / "settings.json",
)
CONFIG_CODEX = (MODELE / ".codex" / "config.toml", RACINE / ".codex" / "config.toml")

# Clés qui ne peuvent que resserrer le bac à sable, avec la seule valeur admise quand il y en a une.
RESSERRENT = {
    "enabled": True,
    "failIfUnavailable": True,
    "allowUnsandboxedCommands": False,
    "filesystem.denyRead": None,
    "filesystem.denyWrite": None,
    "network.deniedDomains": None,
}


def cles(d: dict, prefixe: str = ""):
    for k, v in d.items():
        nom = f"{prefixe}{k}"
        if isinstance(v, dict):
            yield from cles(v, nom + ".")  # un objet vide n'ouvre rien
        else:
            yield nom, v


def ecarts_sandbox(reglages: dict) -> list:
    bac = reglages.get("sandbox")
    if bac is None:
        return []
    if not isinstance(bac, dict):
        return ["« sandbox » n'est pas un objet"]
    ecarts = []
    for nom, valeur in cles(bac):
        if nom not in RESSERRENT:
            ecarts.append(f"sandbox.{nom} élargit ou affaiblit le bac à sable : à régler sur le poste")
        elif RESSERRENT[nom] is not None and valeur is not RESSERRENT[nom]:
            ecarts.append(f"sandbox.{nom} vaut {valeur!r} : seule la valeur {RESSERRENT[nom]!r} est admise")
    return ecarts


def ecarts_codex(texte: str) -> list:
    """Avec tomllib (Python 3.11+), on lit les valeurs : un commentaire ne règle rien. Sans tomllib ou
    sur un fichier illisible, on cherche dans le texte brut, commentaires compris (dans le doute, c'est non)."""
    try:
        import tomllib
        reglages = tomllib.loads(texte)
    except (ImportError, ValueError):
        return ecarts_codex_texte(texte)
    ecarts = []

    def parcourir(valeur):
        if isinstance(valeur, dict):
            for k, v in valeur.items():
                if k == "sandbox_mode" and v == "danger-full-access":
                    ecarts.append('sandbox_mode = "danger-full-access" retire tout bac à sable')
                elif k == "network_access" and v is True:
                    ecarts.append("network_access = true ouvre le réseau aux commandes")
                elif re.search(r"dangerously[-_]bypass", k) and v:
                    ecarts.append("option de contournement du bac à sable")
                parcourir(v)
        elif isinstance(valeur, list):
            for v in valeur:
                parcourir(v)
        elif isinstance(valeur, str) and re.search(r"dangerously[-_]bypass", valeur):  # valeur décodée (\\u…)
            ecarts.append("option de contournement du bac à sable")

    parcourir(reglages)
    if re.search(r"dangerously[-_]bypass", texte) and "option de contournement du bac à sable" not in ecarts:
        # Aussi dans une valeur (notify, args d'un serveur MCP) ou un commentaire : dans le doute, c'est non.
        ecarts.append("option de contournement du bac à sable")
    return ecarts


def ecarts_codex_texte(texte: str) -> list:
    # Sans tomllib (Python < 3.11) : les échappements \uXXXX et \UXXXXXXXX sont décodés avant la recherche.
    texte = re.sub(r"\\u([0-9a-fA-F]{4})|\\U([0-9a-fA-F]{8})",
                   lambda m: chr(int(m.group(1) or m.group(2), 16)) if int(m.group(1) or m.group(2), 16) < 0x110000 else m.group(0),
                   texte)
    ecarts = []
    if re.search(r'sandbox_mode\s*=\s*["\']danger-full-access["\']', texte):
        ecarts.append('sandbox_mode = "danger-full-access" retire tout bac à sable')
    if re.search(r'network_access\s*=\s*true', texte):
        ecarts.append("network_access = true ouvre le réseau aux commandes")
    if re.search(r"dangerously[-_]bypass", texte):
        ecarts.append("option de contournement du bac à sable")
    return ecarts


class ReglagesLivres(unittest.TestCase):
    def test_reglages_claude_ne_desserrent_pas(self):
        for chemin in REGLAGES_CLAUDE:
            if chemin.is_file():
                with self.subTest(fichier=str(chemin.relative_to(RACINE))):
                    reglages = json.loads(chemin.read_text(encoding="utf-8"))
                    self.assertEqual(ecarts_sandbox(reglages), [])

    def test_config_codex_ne_desserre_pas(self):
        for chemin in CONFIG_CODEX:
            if chemin.is_file():
                with self.subTest(fichier=str(chemin.relative_to(RACINE))):
                    self.assertEqual(ecarts_codex(chemin.read_text(encoding="utf-8")), [])

    def test_reglages_locaux_ignores_par_git(self):
        # Les réglages qui élargissent vont dans .claude/settings.local.json : jamais commité.
        ignores = (MODELE / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertIn(".claude/settings.local.json", ignores)


class LeControleMord(unittest.TestCase):
    """Le contrôle refuse bien ce qu'il doit refuser (sinon un test vert ne prouverait rien)."""

    def test_refuse_les_cles_qui_elargissent(self):
        for bac in ({"network": {"allowedDomains": ["*"]}}, {"filesystem": {"allowWrite": ["/"]}},
                    {"excludedCommands": ["git *"]}, {"enableWeakerNestedSandbox": True},
                    {"enableWeakerNetworkIsolation": True}, {"allowAppleEvents": True},
                    {"network": {"allowLocalBinding": True}}, {"network": {"allowAllUnixSockets": True}},
                    {"ignoreViolations": {"*": ["/"]}}, {"autoAllowBashIfSandboxed": True},
                    {"filesystem": {"disabled": True}}):
            with self.subTest(bac=bac):
                self.assertNotEqual(ecarts_sandbox({"sandbox": bac}), [])

    def test_refuse_une_valeur_qui_desserre(self):
        for bac in ({"enabled": False}, {"allowUnsandboxedCommands": True}, {"failIfUnavailable": False}):
            with self.subTest(bac=bac):
                self.assertNotEqual(ecarts_sandbox({"sandbox": bac}), [])

    def test_admet_ce_qui_resserre(self):
        bac = {"enabled": True, "failIfUnavailable": True, "allowUnsandboxedCommands": False,
               "filesystem": {"denyRead": ["~/.ssh"], "denyWrite": ["100-equipe/010-INBOX.md"]},
               "network": {"deniedDomains": ["*"]}}
        self.assertEqual(ecarts_sandbox({"sandbox": bac}), [])
        self.assertEqual(ecarts_sandbox({}), [])
        self.assertEqual(ecarts_sandbox({"sandbox": {"network": {}}}), [])

    def test_codex(self):
        self.assertNotEqual(ecarts_codex('sandbox_mode = "danger-full-access"\n'), [])
        self.assertNotEqual(ecarts_codex("[sandbox_workspace_write]\nnetwork_access = true\n"), [])
        for texte in ("sandbox_mode = 'danger-full-access'\n",
                      "sandbox_workspace_write = { network_access = true }\n",
                      "sandbox_workspace_write.network_access = true\n"):
            with self.subTest(texte=texte):
                self.assertNotEqual(ecarts_codex(texte), [])
        self.assertEqual(ecarts_codex('sandbox_mode = "workspace-write"\n'), [])
        self.assertEqual(ecarts_codex("[sandbox_workspace_write]\nnetwork_access = false\n"), [])
        # Un commentaire ne règle rien ; un « # » dans une chaîne ne cache rien.
        pieges = ('sandbox_workspace_write = { writable_roots = ["""a " # """], network_access = true }\n',
                  "sandbox_workspace_write = { writable_roots = ['''it's # '''], network_access = true }\n",
                  'sandbox_workspace_write = { writable_roots = ["""a\n#"""], network_access = true }\n',
                  'sandbox_workspace_write = { b = "x\\\\", c = "#", network_access = true }\n',
                  "profiles = { p = { n = '''x'y # ''', sandbox_mode = \"danger-full-access\" } }\n")
        for texte in pieges:
            with self.subTest(texte=texte):
                self.assertNotEqual(ecarts_codex(texte), [])
                self.assertNotEqual(ecarts_codex_texte(texte), [])
        if importlib.util.find_spec("tomllib") is not None and sys.modules.get("tomllib", True) is not None:
            self.assertEqual(ecarts_codex('# sandbox_mode = "danger-full-access"\n'), [])
            self.assertEqual(ecarts_codex('sandbox_mode = "workspace-write" # pas danger-full-access\n'), [])
        for texte in ('notify = ["codex", "--dangerously-bypass-approvals-and-sandbox"]\n',
                      '[mcp_servers.x]\nargs = ["--dangerously-bypass-approvals-and-sandbox"]\n',
                      'notify = ["codex", "--\\u0064angerously-bypass-approvals-and-sandbox"]\n'):
            with self.subTest(texte=texte):
                self.assertNotEqual(ecarts_codex(texte), [])
        # Illisible : le texte brut est lu, commentaires compris.
        self.assertNotEqual(ecarts_codex('= # sandbox_mode = "danger-full-access"\n'), [])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    unittest.main(verbosity=1)
