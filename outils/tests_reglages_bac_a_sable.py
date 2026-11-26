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


def sans_commentaires(texte: str) -> str:
    """Retire les commentaires TOML (« # » hors chaîne) : une option citée en commentaire n'a pas d'effet."""
    lignes = []
    for ligne in texte.splitlines():
        guillemet, garde = "", []
        for i, c in enumerate(ligne):
            if guillemet:
                if c == guillemet and not (guillemet == '"' and ligne[i - 1] == "\\"):
                    guillemet = ""
            elif c in "\"'":
                guillemet = c
            elif c == "#":
                break
            garde.append(c)
        lignes.append("".join(garde))
    return "\n".join(lignes)


def ecarts_codex(texte: str) -> list:
    texte = sans_commentaires(texte)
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
        # Un commentaire ne règle rien ; un « # » dans une chaîne n'ouvre pas de commentaire.
        self.assertEqual(ecarts_codex('# sandbox_mode = "danger-full-access"\n'), [])
        self.assertEqual(ecarts_codex('sandbox_mode = "workspace-write" # pas danger-full-access\n'), [])
        self.assertNotEqual(ecarts_codex('note = "#"\nsandbox_mode = "danger-full-access"\n'), [])
        self.assertNotEqual(ecarts_codex('a = "x # y" ; sandbox_mode = "danger-full-access"\n'), [])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    unittest.main(verbosity=1)
