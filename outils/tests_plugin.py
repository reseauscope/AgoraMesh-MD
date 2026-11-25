"""Cas de test du plugin Codex AgoraMesh (plugins/agoramesh/). Bibliothèque standard seule.

  python -B outils/tests_plugin.py

Vérifie : manifeste et catalogue cohérents ; copies des scripts identiques au modèle ;
mêmes événements que .codex/hooks.json et .claude/settings.json ; même rapport que
l'installation manuelle, sous Codex comme sous Claude Code ;
silence hors d'un projet ; plugin jamais modifié par la veille (son empreinte conditionne
l'approbation des hooks) ; scripts du projet jamais exécutés par le plugin.
"""
import hashlib
import json
import os
import re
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
- à : Sol, Lune
- statut : PRÊT POUR LA REVUE

Corps de l'essai.

Opus

---
"""


def lire_json(chemin: Path):
    return json.loads(chemin.read_text(encoding="utf-8"))


def commande(fichier: Path, evenement: str) -> str:
    hooks = lire_json(fichier)["hooks"][evenement]
    handler = hooks[0]["hooks"][0]
    texte = handler.get("commandWindows", handler["command"]) if os.name == "nt" else handler["command"]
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
    """Retire l'heure du relevé, y compris dans la sortie JSON d'un hook, où le rapport tient sur
    une seule ligne (retours à la ligne échappés) : deux lancements de part et d'autre d'un
    changement de minute doivent rester comparables."""
    return re.sub(r"- Relevé : \d{4}-\d{2}-\d{2} \d{2}:\d{2} [+-]\d{4}", "- Relevé : <heure>", texte)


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
        ide["claude"] = "Lune"
        (outil / "agents-ide.json").write_text(json.dumps(ide, ensure_ascii=False), encoding="utf-8")
        inbox = dossier / "100-equipe" / "010-INBOX.md"
        with open(inbox, "a", encoding="utf-8", newline="\n") as f:
            f.write(ENTREE)
        return dossier

    def lancer(self, cmd: str, cwd: Path, stdin: dict, plugin_root=True, hote="codex", projet=None):
        """hote : « codex » (PLUGIN_ROOT et CLAUDE_PLUGIN_ROOT, comme Codex), « claude »
        (CLAUDE_PLUGIN_ROOT seule, comme Claude Code) ; plugin_root=False : aucune des deux."""
        env = {k: v for k, v in os.environ.items()
               if k not in ("AGENT_NOM", "PLUGIN_ROOT", "CLAUDE_PLUGIN_ROOT", "CLAUDE_PROJECT_DIR")}
        if plugin_root:
            env["CLAUDE_PLUGIN_ROOT"] = str(self.plugin)
            if hote == "codex":
                env["PLUGIN_ROOT"] = str(self.plugin)
        if projet is not None:
            env["CLAUDE_PROJECT_DIR"] = str(projet)
        r = subprocess.run(cmd, shell=True, cwd=str(cwd), env=env, input=json.dumps(stdin).encode("utf-8"),
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
        return r.stdout.decode("utf-8"), r.stderr.decode("utf-8", "replace")

    def plugin_cmd(self, evenement: str) -> str:
        return commande(self.plugin / "hooks" / "hooks.json", evenement)

    def manuel_cmd(self, evenement: str, hote="codex") -> str:
        if hote == "claude":
            return commande(MODELE / ".claude" / "settings.json", evenement)
        return commande(MODELE / ".codex" / "hooks.json", evenement)

    # Structure

    def test_manifeste_et_catalogue(self):
        m = lire_json(PLUGIN / ".codex-plugin" / "plugin.json")
        cat = lire_json(RACINE / ".agents" / "plugins" / "marketplace.json")
        self.assertEqual(m["name"], PLUGIN.name)
        self.assertEqual([p["name"] for p in cat["plugins"]], [m["name"]])
        self.assertEqual(cat["plugins"][0]["source"], {"source": "local", "path": "./plugins/agoramesh"})
        self.assertEqual(m["hooks"], "./hooks/hooks.json")
        self.assertTrue((PLUGIN / m["hooks"]).is_file())
        self.assertLessEqual(len(m["interface"]["defaultPrompt"]), 3)
        self.assertEqual(m["license"], "MIT")
        self.assertEqual((PLUGIN / "LICENSE").read_bytes(), (RACINE / "LICENSE").read_bytes())

    def test_manifeste_et_catalogue_claude(self):
        """Un seul dossier de plugin pour les deux hôtes, une seule version partout."""
        codex = lire_json(PLUGIN / ".codex-plugin" / "plugin.json")
        m = lire_json(PLUGIN / ".claude-plugin" / "plugin.json")
        cat = lire_json(RACINE / ".claude-plugin" / "marketplace.json")
        cat_codex = lire_json(RACINE / ".agents" / "plugins" / "marketplace.json")
        self.assertEqual(m["name"], codex["name"])
        self.assertEqual(cat["name"], cat_codex["name"])  # même sélecteur agoramesh@agoramesh-md
        self.assertEqual([(p["name"], p["source"]) for p in cat["plugins"]], [(m["name"], "./plugins/agoramesh")])
        self.assertEqual({m["version"], cat["plugins"][0]["version"], codex["version"]},
                         {lire_json(synchroniser_plugin.REGISTRE)["version"]})
        self.assertEqual(m["network"], {"hosts": []})  # aucun accès réseau, déclaré au validateur de Claude Code
        self.assertEqual(m["license"], codex["license"])
        self.assertNotIn("hooks", m)  # Claude Code lit hooks/hooks.json par défaut, sans déclaration

    def test_noms_figes(self):
        """Identifiants d'installation (agoramesh@agoramesh-md) : un renommage casse les installations."""
        for f in (PLUGIN / ".claude-plugin" / "plugin.json", PLUGIN / ".codex-plugin" / "plugin.json"):
            self.assertEqual(lire_json(f)["name"], "agoramesh")
        for f in (RACINE / ".claude-plugin" / "marketplace.json", RACINE / ".agents" / "plugins" / "marketplace.json"):
            self.assertEqual(lire_json(f)["name"], "agoramesh-md")
            self.assertEqual([p["name"] for p in lire_json(f)["plugins"]], ["agoramesh"])

    def test_version_suit_le_contenu(self):
        """Claude Code ne met à jour un plugin installé que si sa version change : toute modification
        de plugins/agoramesh/ doit s'accompagner d'une nouvelle version."""
        reg = lire_json(synchroniser_plugin.REGISTRE)
        self.assertEqual(synchroniser_plugin.versions_declarees(), {reg["version"]})
        self.assertEqual(synchroniser_plugin.empreinte_plugin(), reg["empreinte"],
                         f"plugins/agoramesh/ a changé sous la version {reg['version']} : l'augmenter dans les deux "
                         "manifestes et .claude-plugin/marketplace.json, puis lancer "
                         "python outils/synchroniser_plugin.py --enregistrer-version")

    def test_enregistrer_version_refuse_une_version_inchangee(self):
        s = synchroniser_plugin
        racine = self.tmp / "depot"
        plugin = racine / "plugins" / "agoramesh"
        shutil.copytree(PLUGIN, plugin)
        (racine / ".claude-plugin").mkdir()
        shutil.copyfile(RACINE / ".claude-plugin" / "marketplace.json", racine / ".claude-plugin" / "marketplace.json")
        manifestes = (plugin / ".claude-plugin" / "plugin.json", plugin / ".codex-plugin" / "plugin.json")
        catalogue = racine / ".claude-plugin" / "marketplace.json"
        registre = racine / "plugin-version.json"
        args = dict(dossier=plugin, registre=registre, manifestes=manifestes, catalogue=catalogue)

        def poser_version(v):
            for f in (*manifestes, catalogue):
                f.write_text(re.sub(r'"version": "[^"]*"', f'"version": "{v}"', f.read_text(encoding="utf-8")),
                             encoding="utf-8")

        poser_version("1.0.0")
        self.assertTrue(s.enregistrer_version(**args).startswith("enregistré"))
        self.assertEqual(s.enregistrer_version(**args), "déjà enregistré")
        (plugin / "README.md").write_text("changé\n", encoding="utf-8")
        with self.assertRaises(ValueError):  # contenu changé, version identique
            s.enregistrer_version(**args)
        poser_version("0.9.0")
        with self.assertRaises(ValueError):  # version en recul
            s.enregistrer_version(**args)
        poser_version("1.0.1")
        self.assertTrue(s.enregistrer_version(**args).startswith("enregistré"))
        self.assertEqual(lire_json(registre)["version"], "1.0.1")
        manifestes[0].write_text(manifestes[0].read_text(encoding="utf-8").replace("1.0.1", "1.0.2"), encoding="utf-8")
        with self.assertRaises(ValueError):  # versions différentes entre fichiers
            s.enregistrer_version(**args)

    def test_descriptions_annoncent_ce_que_font_les_hooks(self):
        """Grille d'Anthropic : la description d'installation ne doit rien cacher de ce que font les hooks."""
        evenements = set(lire_json(PLUGIN / "hooks" / "hooks.json")["hooks"])
        self.assertEqual(evenements, {"SessionStart", "UserPromptSubmit", "PreToolUse", "PostToolUse"})
        textes = [lire_json(PLUGIN / ".claude-plugin" / "plugin.json")["description"],
                  lire_json(PLUGIN / ".codex-plugin" / "plugin.json")["description"],
                  lire_json(PLUGIN / ".codex-plugin" / "plugin.json")["interface"]["longDescription"],
                  lire_json(RACINE / ".claude-plugin" / "marketplace.json")["plugins"][0]["description"]]
        for texte in textes:
            for mot in ("démarrage", "message", "lecture",  # SessionStart, UserPromptSubmit, PostToolUse
                        "réécriture de 010-INBOX.md",  # PreToolUse : refus
                        "Hors d'un projet AgoraMesh-MD", "Aucun accès réseau", "100-equipe/outil-veille-inbox/"):
                self.assertIn(mot, texte)

    def test_copies_identiques_au_modele(self):
        self.assertEqual(synchroniser_plugin.ecarts(), [])

    def test_memes_evenements_que_l_installation_manuelle(self):
        plugin = lire_json(PLUGIN / "hooks" / "hooks.json")["hooks"]
        manuels = [lire_json(MODELE / ".codex" / "hooks.json")["hooks"],
                   lire_json(MODELE / ".claude" / "settings.json")["hooks"]]
        for manuel in manuels:
            self.assertEqual(set(plugin), set(manuel))
        self.assertEqual(plugin["SessionStart"][0]["matcher"], manuels[0]["SessionStart"][0]["matcher"])
        # Le filtre de PostToolUse couvre exactement l'union de ceux de Codex et de Claude Code.
        filtre = plugin["PostToolUse"][0]["matcher"]
        manuels_filtres = [m["PostToolUse"][0]["matcher"] for m in manuels]
        for outil in ("Bash", "Read", "read_file", "PowerShell", "Grep", "Write", "Edit", "apply_patch"):
            attendu = any(re.search(f, outil) for f in manuels_filtres)
            self.assertEqual(bool(re.search(filtre, outil)), attendu, outil)

    def test_controle_d_ecriture_aux_memes_outils(self):
        """PreToolUse du plugin : l'union des outils de Codex et de Claude Code, rien de plus."""
        plugin = lire_json(PLUGIN / "hooks" / "hooks.json")["hooks"]["PreToolUse"][0]["matcher"]
        manuels = [lire_json(MODELE / ".codex" / "hooks.json")["hooks"]["PreToolUse"][0]["matcher"],
                   lire_json(MODELE / ".claude" / "settings.json")["hooks"]["PreToolUse"][0]["matcher"]]
        for outil in ("Bash", "PowerShell", "Write", "Edit", "MultiEdit", "apply_patch", "Read", "Grep", "read_file"):
            attendu = any(re.search(f, outil) for f in manuels)
            self.assertEqual(bool(re.search(plugin, outil)), attendu, outil)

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

    def test_reecriture_de_l_inbox_refusee(self):
        """Ajout seul (AGENTS.md § 7) : le plugin refuse une réécriture de l'INBOX, sous les deux hôtes."""
        q = self.projet("garde")
        inbox = q / "100-equipe" / "010-INBOX.md"
        avant = inbox.read_bytes()
        for hote in ("codex", "claude"):
            ecrase = {"cwd": str(q), "tool_name": "Bash", "tool_input": {"command": "echo x > 100-equipe/010-INBOX.md"}}
            sortie, _ = self.lancer(self.plugin_cmd("PreToolUse"), q, ecrase, hote=hote)
            self.assertEqual(json.loads(sortie)["hookSpecificOutput"]["permissionDecision"], "deny", hote)
            ajout = {"cwd": str(q), "tool_name": "Bash", "tool_input": {"command": "echo x >> 100-equipe/010-INBOX.md"}}
            sortie, _ = self.lancer(self.plugin_cmd("PreToolUse"), q, ajout, hote=hote)
            self.assertEqual(sortie, "", hote)
        correctif = {"cwd": str(q), "tool_name": "apply_patch", "tool_input": {"command":
                     "*** Begin Patch\n*** Update File: 100-equipe/010-INBOX.md\n@@\n-## titre\n+## autre\n*** End Patch"}}
        sortie, _ = self.lancer(self.plugin_cmd("PreToolUse"), q, correctif)
        self.assertEqual(json.loads(sortie)["hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertEqual(inbox.read_bytes(), avant)
        self.assertEqual(empreinte(self.plugin), self.empreinte_plugin)

    def test_panne_visible(self):
        """Veille en panne : l'agent lit l'avis dans son contexte au lieu d'un silence (AGENTS.md § 6)."""
        q = self.projet("panne")
        (self.plugin / "scripts" / "veille_inbox.py").write_text("raise ImportError('cassé')\n", encoding="utf-8")
        sortie, _ = self.lancer(self.plugin_cmd("SessionStart"), q, {"cwd": str(q)})
        self.assertIn("VEILLE INBOX EN PANNE", sortie)
        lecture = {"cwd": str(q), "tool_name": "Bash", "tool_input": {"command": "cat 100-equipe/010-INBOX.md"}}
        sortie, _ = self.lancer(self.plugin_cmd("PostToolUse"), q, lecture)
        self.assertIn("VEILLE INBOX EN PANNE", json.loads(sortie)["hookSpecificOutput"]["additionalContext"])
        (self.plugin / "scripts" / "veille_hook.py").write_text("raise ImportError('cassé')\n", encoding="utf-8")
        ecrase = {"cwd": str(q), "tool_name": "Bash", "tool_input": {"command": "echo x > 100-equipe/010-INBOX.md"}}
        sortie, _ = self.lancer(self.plugin_cmd("PreToolUse"), q, ecrase)
        self.assertEqual(json.loads(sortie)["hookSpecificOutput"]["permissionDecision"], "deny")
        autre = {"cwd": str(q), "tool_name": "Bash", "tool_input": {"command": "echo x > notes.md"}}
        sortie, _ = self.lancer(self.plugin_cmd("PreToolUse"), q, autre)
        self.assertEqual(sortie, "")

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

    def test_sequence_sous_claude_identique_a_l_installation_manuelle(self):
        lecture = {"tool_name": "Read", "tool_input": {"file_path": "100-equipe/010-INBOX.md"}}
        sequence = [("SessionStart", {}), ("UserPromptSubmit", {"prompt": "bonjour"}),
                    ("PostToolUse", lecture), ("PostToolUse", lecture)]
        sorties = {}
        for mode in ("manuel", "plugin"):
            p = self.projet(mode)
            sorties[mode] = []
            for evenement, donnees in sequence:
                if mode == "manuel":
                    sortie, _ = self.lancer(self.manuel_cmd(evenement, "claude"), p, dict(donnees, cwd=str(p)),
                                            plugin_root=False, projet=p)
                else:
                    sortie, _ = self.lancer(self.plugin_cmd(evenement), p / "Dev", dict(donnees, cwd=str(p / "Dev")),
                                            hote="claude", projet=p)
                sorties[mode].append(sans_releve(sortie))
        self.assertIn("#261125-1000-opus", sorties["plugin"][0])
        self.assertEqual(sorties["manuel"], sorties["plugin"])
        # Pointeur propre à Claude Code (agent « Lune »), pas celui de Codex.
        noms = sorted(f.name for f in (self.tmp / "plugin" / "100-equipe" / "outil-veille-inbox").iterdir())
        self.assertTrue(any("lune" in n.lower() for n in noms), noms)
        self.assertFalse(any("sol" in n.lower() or "codex" in n.lower() for n in noms), noms)
        self.assertEqual(empreinte(self.plugin), self.empreinte_plugin)

    def test_silence_hors_projet(self):
        vide = self.tmp / "autre-projet"
        vide.mkdir()
        for evenement in ("SessionStart", "UserPromptSubmit"):
            sortie, erreur = self.lancer(self.plugin_cmd(evenement), vide, {"cwd": str(vide)})
            self.assertEqual((sortie, erreur), ("", ""))

    def test_silence_sans_plugin_root(self):
        """Ni PLUGIN_ROOT (Codex) ni CLAUDE_PLUGIN_ROOT (Claude Code) : rien."""
        p = self.projet("p")
        sortie, erreur = self.lancer(self.plugin_cmd("SessionStart"), p, {"cwd": str(p)}, plugin_root=False)
        self.assertEqual((sortie, erreur), ("", ""))

    def test_silence_hors_projet_sous_claude(self):
        vide = self.tmp / "autre-projet"
        vide.mkdir()
        sortie, erreur = self.lancer(self.plugin_cmd("SessionStart"), vide, {"cwd": str(vide)}, hote="claude")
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

    @unittest.skipIf(os.name == "nt", "liens symboliques : droits particuliers sous Windows")
    def test_liens_symboliques_jamais_suivis(self):
        """Correctif du modèle (écriture sûre) actif à travers le plugin : un fichier de la veille
        remplacé par un lien vers l'extérieur du projet n'est pas écrasé."""
        p = self.projet("p")
        outil = p / "100-equipe" / "outil-veille-inbox"
        self.lancer(self.plugin_cmd("SessionStart"), p, {"cwd": str(p)})
        dehors = self.tmp / "dehors.txt"
        dehors.write_text("intact", encoding="utf-8")
        crees = [f for f in outil.iterdir() if f.name.startswith((".inbox-lastread", "derniere-detection", ".dernier"))]
        self.assertTrue(crees)
        for f in crees:
            f.unlink()
            f.symlink_to(dehors)
        with open(p / "100-equipe" / "010-INBOX.md", "a", encoding="utf-8", newline="\n") as f:
            f.write(ENTREE.replace("#261125-1000-opus", "#261125-1001-opus"))
        for evenement in ("SessionStart", "UserPromptSubmit"):
            self.lancer(self.plugin_cmd(evenement), p, {"cwd": str(p), "prompt": "x"})
        self.assertEqual(dehors.read_text(encoding="utf-8"), "intact")
        self.assertEqual(empreinte(self.plugin), self.empreinte_plugin)

    def test_entree_illisible_sans_blocage(self):
        p = self.projet("p")
        env_cmd = self.plugin_cmd("SessionStart")
        r = subprocess.run(env_cmd, shell=True, cwd=str(p), input=b"\xff{pas du json",
                           env=dict(os.environ, PLUGIN_ROOT=str(self.plugin), CLAUDE_PLUGIN_ROOT=str(self.plugin)),
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        self.assertEqual(r.returncode, 0)
        self.assertIn("Veille INBOX", r.stdout.decode("utf-8"))  # repli sur le dossier courant


if __name__ == "__main__":
    unittest.main(verbosity=2)
