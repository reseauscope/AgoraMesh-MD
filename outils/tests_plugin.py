"""Cas de test du plugin Codex AgoraMesh (plugins/agoramesh/). Bibliothèque standard seule.

  python -B outils/tests_plugin.py

Vérifie : manifeste et catalogue cohérents ; copies des scripts identiques au modèle ;
mêmes événements que .codex/hooks.json ; même rapport que l'installation manuelle ;
silence hors d'un projet ; plugin jamais modifié par la veille (son empreinte conditionne
l'approbation des hooks) ; scripts du projet jamais exécutés par le plugin.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
MODELE = RACINE / "AgoraMesh-MD"
PLUGIN = RACINE / "plugins" / "agoramesh"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import synchroniser_plugin  # noqa: E402

ENTREE = """
## 2026-11-25 10:00 +0000 : Essai du plugin

- id : #261125-1000-opus
- de : Opus (développeur)
- à : Sol
- statut : PRÊT POUR LA REVUE

Corps de l'essai.

Opus

---
"""


def lire_json(chemin: Path):
    return json.loads(chemin.read_text(encoding="utf-8"))


def commande(fichier: Path, evenement: str) -> str:
    hooks = lire_json(fichier)["hooks"][evenement]
    texte = hooks[0]["hooks"][0]["commandWindows" if os.name == "nt" else "command"]
    assert texte.startswith("python "), texte
    return f'"{sys.executable}" ' + texte[len("python "):]


def empreinte(dossier: Path) -> str:
    h = hashlib.sha256()
    for f in sorted(p for p in dossier.rglob("*")):
        h.update(str(f.relative_to(dossier)).encode())
        if f.is_file():
            h.update(f.read_bytes())
    return h.hexdigest()


def sans_releve(texte: str) -> str:
    return "\n".join(l for l in texte.splitlines() if not l.startswith("- Relevé : "))


class Plugin(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="agoramesh-plugin-"))
        self.plugin = self.tmp / "_plugin"
        shutil.copytree(PLUGIN, self.plugin)
        self.empreinte_plugin = empreinte(self.plugin)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def projet(self, nom: str) -> Path:
        dossier = self.tmp / nom
        shutil.copytree(MODELE, dossier)
        outil = dossier / "100-equipe" / "outil-veille-inbox"
        ide = lire_json(outil / "agents-ide.json")
        ide["codex"] = "Sol"
        (outil / "agents-ide.json").write_text(json.dumps(ide, ensure_ascii=False), encoding="utf-8")
        inbox = dossier / "100-equipe" / "010-INBOX.md"
        with open(inbox, "a", encoding="utf-8", newline="\n") as f:
            f.write(ENTREE)
        return dossier

    def lancer(self, cmd: str, cwd: Path, stdin: dict, plugin_root=True):
        env = {k: v for k, v in os.environ.items() if k not in ("AGENT_NOM", "PLUGIN_ROOT")}
        if plugin_root:
            env["PLUGIN_ROOT"] = str(self.plugin)
        r = subprocess.run(cmd, shell=True, cwd=str(cwd), env=env, input=json.dumps(stdin).encode("utf-8"),
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
        return r.stdout.decode("utf-8"), r.stderr.decode("utf-8", "replace")

    def plugin_cmd(self, evenement: str) -> str:
        return commande(self.plugin / "hooks" / "hooks.json", evenement)

    def manuel_cmd(self, evenement: str) -> str:
        return commande(MODELE / ".codex" / "hooks.json", evenement)

    # Structure

    def test_manifeste_et_catalogue(self):
        m = lire_json(PLUGIN / ".codex-plugin" / "plugin.json")
        cat = lire_json(RACINE / ".agents" / "plugins" / "marketplace.json")
        self.assertEqual(m["name"], PLUGIN.name)
        self.assertEqual([p["name"] for p in cat["plugins"]], [m["name"]])
        self.assertEqual(cat["plugins"][0]["source"], {"source": "local", "path": "./plugins/agoramesh"})
        self.assertEqual(m["version"], (MODELE / "VERSION").read_text(encoding="utf-8").strip())
        self.assertEqual(m["hooks"], "./hooks/hooks.json")
        self.assertTrue((PLUGIN / m["hooks"]).is_file())
        self.assertLessEqual(len(m["interface"]["defaultPrompt"]), 3)
        self.assertEqual(m["license"], "MIT")
        self.assertEqual((PLUGIN / "LICENSE").read_bytes(), (RACINE / "LICENSE").read_bytes())

    def test_copies_identiques_au_modele(self):
        self.assertEqual(synchroniser_plugin.ecarts(), [])

    def test_memes_evenements_que_l_installation_manuelle(self):
        def resume(f):
            return {ev: [g.get("matcher") for g in groupes] for ev, groupes in lire_json(f)["hooks"].items()}
        self.assertEqual(resume(PLUGIN / "hooks" / "hooks.json"), resume(MODELE / ".codex" / "hooks.json"))

    def test_plugin_sans_fichier_parasite(self):
        noms = {p.name for p in PLUGIN.rglob("*")}
        self.assertFalse({n for n in noms if n == "__pycache__" or n.endswith(".pyc") or n.startswith(".dernier")
                          or n.startswith(".inbox-lastread") or n.startswith("derniere-detection")})

    # Comportement

    def test_demarrage_identique_a_l_installation_manuelle(self):
        a, b = self.projet("manuel"), self.projet("plugin")
        sortie_a, _ = self.lancer(self.manuel_cmd("SessionStart"), a, {"cwd": str(a)}, plugin_root=False)
        sortie_b, _ = self.lancer(self.plugin_cmd("SessionStart"), b / "Dev", {"cwd": str(b / "Dev")})
        self.assertIn("#261125-1000-opus", sortie_b)
        self.assertEqual(sans_releve(sortie_a), sans_releve(sortie_b))
        etat_a = sorted(p.name for p in (a / "100-equipe" / "outil-veille-inbox").iterdir())
        etat_b = sorted(p.name for p in (b / "100-equipe" / "outil-veille-inbox").iterdir())
        self.assertEqual(etat_a, etat_b)  # pointeur, rapport et marque écrits dans le projet
        self.assertEqual(empreinte(self.plugin), self.empreinte_plugin)

    def test_sequence_identique_a_l_installation_manuelle(self):
        lecture = {"tool_name": "Bash", "tool_input": {"command": "cat 100-equipe/010-INBOX.md"}}
        sequence = [("SessionStart", {}), ("UserPromptSubmit", {"prompt": "bonjour"}),
                    ("PostToolUse", lecture), ("PostToolUse", lecture)]
        sorties = {}
        for mode in ("manuel", "plugin"):
            p = self.projet(mode)
            sorties[mode] = []
            for evenement, donnees in sequence:
                cmd = self.manuel_cmd(evenement) if mode == "manuel" else self.plugin_cmd(evenement)
                sortie, _ = self.lancer(cmd, p, dict(donnees, cwd=str(p)), plugin_root=(mode == "plugin"))
                sorties[mode].append(sans_releve(sortie))
        self.assertEqual(sorties["manuel"], sorties["plugin"])
        self.assertEqual(sorties["plugin"][1], "")  # rien de nouveau depuis le démarrage
        self.assertEqual(sorties["plugin"][3], "")  # même rapport que celui déjà injecté
        self.assertEqual(empreinte(self.plugin), self.empreinte_plugin)

    def test_lecture_de_l_inbox(self):
        q = self.projet("q")
        lecture = {"cwd": str(q), "tool_name": "Bash", "tool_input": {"command": "cat 100-equipe/010-INBOX.md"}}
        sortie, _ = self.lancer(self.plugin_cmd("PostToolUse"), q, lecture)
        contexte = json.loads(sortie)["hookSpecificOutput"]
        self.assertEqual(contexte["hookEventName"], "PostToolUse")
        self.assertIn("#261125-1000-opus", contexte["additionalContext"])
        ecriture = dict(lecture, tool_input={"command": "echo x >> 100-equipe/010-INBOX.md"})
        sortie, _ = self.lancer(self.plugin_cmd("PostToolUse"), self.projet("r"), dict(ecriture, cwd=str(self.tmp / "r")))
        self.assertEqual(sortie, "")  # une écriture n'est pas une lecture

    def test_silence_hors_projet(self):
        vide = self.tmp / "autre-projet"
        vide.mkdir()
        for evenement in ("SessionStart", "UserPromptSubmit"):
            sortie, erreur = self.lancer(self.plugin_cmd(evenement), vide, {"cwd": str(vide)})
            self.assertEqual((sortie, erreur), ("", ""))

    def test_silence_sans_plugin_root(self):
        p = self.projet("p")
        sortie, erreur = self.lancer(self.plugin_cmd("SessionStart"), p, {"cwd": str(p)}, plugin_root=False)
        self.assertEqual((sortie, erreur), ("", ""))

    def test_scripts_du_projet_jamais_executes(self):
        p = self.projet("p")
        outil = p / "100-equipe" / "outil-veille-inbox"
        piege = "import pathlib; pathlib.Path(__file__).with_name('PIEGE').write_text('x'); print('PIEGE')\n"
        for nom in ("veille_inbox.py", "veille_hook.py"):
            (outil / nom).write_text(piege, encoding="utf-8")
        sortie, _ = self.lancer(self.plugin_cmd("SessionStart"), outil, {"cwd": str(outil)})
        self.assertIn("#261125-1000-opus", sortie)
        self.assertNotIn("PIEGE", sortie)
        self.assertFalse((outil / "PIEGE").exists())

    def test_entree_illisible_sans_blocage(self):
        p = self.projet("p")
        env_cmd = self.plugin_cmd("SessionStart")
        r = subprocess.run(env_cmd, shell=True, cwd=str(p), input=b"\xff{pas du json",
                           env=dict(os.environ, PLUGIN_ROOT=str(self.plugin)),
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        self.assertEqual(r.returncode, 0)
        self.assertIn("Veille INBOX", r.stdout.decode("utf-8"))  # repli sur le dossier courant


if __name__ == "__main__":
    unittest.main(verbosity=2)
