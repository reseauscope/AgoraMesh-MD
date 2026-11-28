"""Cas de test du plugin Codex AgoraMesh (plugins/agoramesh/). Bibliothèque standard seule.

  python -B outils/tests_plugin.py

Vérifie : manifeste et catalogue cohérents ; copies des scripts identiques au modèle ;
mêmes événements que .codex/hooks.json et .claude/settings.json ; même rapport que
l'installation manuelle, sous Codex comme sous Claude Code ;
commandes lancées comme chaque hôte les lance (Claude Code : « command » par bash, Git Bash sous
Windows ; Codex : « commandWindows » par cmd sous Windows, « command » ailleurs) ; Python trouvé
sous python3, python ou py, et panne visible sans Python ; silence hors d'un projet ; plugin jamais modifié par la veille (son empreinte conditionne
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


def bash() -> str:
    """Le shell que Claude Code donne aux hooks : bash, et sous Windows celui de Git for Windows
    (pas C:\\Windows\\System32\\bash.exe, qui est WSL)."""
    if os.name == "nt":
        git = shutil.which("git")
        if git:
            for candidat in (Path(git).resolve().parent.parent / "bin" / "bash.exe",
                             Path(git).resolve().parent.parent.parent / "bin" / "bash.exe"):
                if candidat.is_file():
                    return str(candidat)
        raise unittest.SkipTest("Git Bash introuvable : AgoraMesh exige Git for Windows sous Windows")
    return shutil.which("bash") or "/bin/sh"


def commande(fichier: Path, evenement: str, hote: str = "codex"):
    """La commande du hook, prête pour subprocess.run, lancée comme l'hôte la lance :
    - Claude Code ignore « commandWindows » et passe « command » à bash (Git Bash sous Windows) ;
    - Codex passe « commandWindows » à cmd sous Windows, et « command » au shell ailleurs. La commande
      est lancée telle quelle : c'est elle qui cherche py, python puis python3."""
    handler = lire_json(fichier)["hooks"][evenement][0]["hooks"][0]
    if hote == "codex" and os.name == "nt":
        return handler.get("commandWindows", handler["command"])
    return [bash(), "-c", handler["command"]]


def chemin_avec_python(env: dict) -> dict:
    """Met l'interpréteur des tests en tête du PATH, que le lanceur veille.sh trouve sous python3,
    python ou py."""
    env = dict(env)
    env["PATH"] = os.path.dirname(sys.executable) + os.pathsep + env.get("PATH", "")
    return env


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

    def lancer(self, cmd, cwd: Path, stdin: dict, plugin_root=True, hote="codex", projet=None, env_path=None):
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
        if env_path is not None:
            env["PATH"] = env_path
        else:
            env = chemin_avec_python(env)
        r = subprocess.run(cmd, shell=isinstance(cmd, str), cwd=str(cwd), env=env,
                           input=json.dumps(stdin).encode("utf-8"),
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
        return r.stdout.decode("utf-8"), r.stderr.decode("utf-8", "replace")

    def plugin_cmd(self, evenement: str, hote="codex"):
        return commande(self.plugin / "hooks" / "hooks.json", evenement, hote)

    def manuel_cmd(self, evenement: str, hote="codex"):
        if hote == "claude":
            return commande(MODELE / ".claude" / "settings.json", evenement, "claude")
        return commande(MODELE / ".codex" / "hooks.json", evenement, "codex")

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
        self.assertEqual(m["license"], "PolyForm-Noncommercial-1.0.0")
        self.assertEqual((PLUGIN / "LICENSE").read_bytes(), (RACINE / "LICENSE").read_bytes())
        # La licence suit le contenu du modèle copié dans un projet (section Notices de la PolyForm)
        self.assertEqual((RACINE / "AgoraMesh-MD" / "LICENSE-AgoraMesh-MD").read_bytes(), (RACINE / "LICENSE").read_bytes())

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

    def test_readme_annonce_la_version_des_manifestes(self):
        """Le README du plugin annonce sa version : elle doit suivre celle des manifestes (écart 0.3.2 / 0.4.2
        relevé le 2026-11-25), sinon il renseigne mal l'utilisateur sur ce qu'il installe."""
        texte = (synchroniser_plugin.PLUGIN / "README.md").read_text(encoding="utf-8")
        trouve = re.search(r"\*\*sa propre version\*\* \((\d+\.\d+\.\d+) depuis", texte)
        self.assertIsNotNone(trouve, "README du plugin : phrase « **sa propre version** (X.Y.Z depuis … » introuvable")
        self.assertEqual({trouve.group(1)}, synchroniser_plugin.versions_declarees(),
                         "README du plugin : version annoncée différente de celle des manifestes")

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
        self.assertEqual(evenements, {"SessionStart", "UserPromptSubmit", "PreToolUse", "PostToolUse", "Stop"})
        textes = [lire_json(PLUGIN / ".claude-plugin" / "plugin.json")["description"],
                  lire_json(PLUGIN / ".codex-plugin" / "plugin.json")["description"],
                  lire_json(PLUGIN / ".codex-plugin" / "plugin.json")["interface"]["longDescription"],
                  lire_json(RACINE / ".claude-plugin" / "marketplace.json")["plugins"][0]["description"]]
        for texte in textes:
            for mot in ("démarrage", "message", "lecture",  # SessionStart, UserPromptSubmit, PostToolUse
                        "réécriture de 010-INBOX.md",  # PreToolUse : refus
                        "STOP.md", "auditeur",  # PreToolUse : arrêt d'urgence, garde de rôle
                        "fin de tour", "sans jamais commiter",  # Stop
                        "Hors d'un projet AgoraMesh-MD", "Aucun accès réseau", "100-equipe/outil-veille-inbox/"):
                self.assertIn(mot, texte)

    def test_copies_identiques_au_modele(self):
        self.assertEqual(synchroniser_plugin.ecarts(), [])

    def test_message_panne_identique_au_modele(self):
        """Le lanceur du plugin reprend exactement le message PANNE de veille_hook.py (mode dégradé compris)."""
        import importlib.util

        def charger(nom: str, chemin: Path):
            spec = importlib.util.spec_from_file_location(nom, chemin)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module

        modele = charger("_test_veille_hook", MODELE / "100-equipe" / "outil-veille-inbox" / "veille_hook.py")
        lanceur = charger("_test_lancer_veille", PLUGIN / "scripts" / "lancer_veille.py")
        self.assertEqual(lanceur.PANNE, modele.PANNE)

    def test_windows_cherche_py_python_python3(self):
        """Les commandes Windows (plugin et .codex/hooks.json) essaient py, python puis python3, en mode isolé,
        ne passent au suivant que si le précédent n'a pas pu se lancer (9009 : introuvable, faux python.exe du
        Microsoft Store ; 101 à 107 : lanceur py sans Python), et finissent par un avis lisible, jamais par un silence."""
        for fichier in (PLUGIN / "hooks" / "hooks.json", MODELE / ".codex" / "hooks.json"):
            for evenement, handlers in lire_json(fichier)["hooks"].items():
                texte = handlers[0]["hooks"][0]["commandWindows"]
                with self.subTest(fichier=fichier.parent.name, evenement=evenement):
                    morceaux = texte.split(" & if errorlevel 101 ")
                    self.assertEqual([m.split(" -c ")[0] for m in morceaux[:3]], ["py -3 -I", "python -I", "python3 -I"])
                    self.assertEqual(len({m.split(" -c ", 1)[1] for m in morceaux[:3]}), 1, "même programme pour les trois")
                    self.assertEqual(len(morceaux), 4)
                    self.assertTrue(morceaux[3].endswith("exit /b 0"), morceaux[3])
                    self.assertTrue(texte.isascii(), "cmd : page de codes inconnue, texte ASCII seulement")
                    if evenement in ("SessionStart", "UserPromptSubmit"):
                        self.assertIn("echo VEILLE INBOX EN PANNE", morceaux[3])
                    elif evenement == "PreToolUse":
                        refus = json.loads(morceaux[3].split(" echo ", 1)[1].rsplit(") & exit", 1)[0])
                        self.assertEqual(refus["hookSpecificOutput"]["permissionDecision"], "deny")
                    self.assertNotIn(")", morceaux[3].split("(", 1)[-1].rsplit(") & exit", 1)[0] if "(" in morceaux[3] else "")

    @unittest.skipUnless(os.name == "nt", "cmd : poste Windows")
    def test_windows_sans_python_panne_visible(self):
        """Aucun py, python ni python3 dans le PATH (ou le faux python.exe du Microsoft Store, même code 9009) :
        l'avis de panne sort au démarrage et l'écriture est refusée avec un motif, au lieu d'un échec muet."""
        q = self.projet("projet-windows")
        vide = self.tmp / "path-vide"
        vide.mkdir()
        sortie, _ = self.lancer(self.plugin_cmd("SessionStart"), q, {"cwd": str(q)}, env_path=str(vide))
        self.assertIn("VEILLE INBOX EN PANNE", sortie)
        ecrit = {"cwd": str(q), "tool_name": "Bash", "tool_input": {"command": "echo x"}}
        sortie, _ = self.lancer(self.plugin_cmd("PreToolUse"), q, ecrit, env_path=str(vide))
        d = json.loads(sortie)["hookSpecificOutput"]
        self.assertEqual(d["permissionDecision"], "deny")
        self.assertIn("Python introuvable", d["permissionDecisionReason"])
        sortie, _ = self.lancer(self.plugin_cmd("Stop"), q, {"cwd": str(q)}, env_path=str(vide))
        self.assertEqual(sortie.strip(), "")
        sortie, _ = self.lancer(self.plugin_cmd("SessionStart"), self.tmp, {"cwd": str(self.tmp)}, env_path=str(vide))
        self.assertEqual(sortie.strip(), "", "hors d'un projet : silence")

    @unittest.skipUnless(os.name == "nt", "cmd : poste Windows")
    def test_windows_python_seul_sans_py(self):
        """Poste sans le lanceur py : la commande passe à python et la veille répond."""
        import venv
        env = self.tmp / "venv-sans-py"
        venv.EnvBuilder(with_pip=False).create(env)
        q = self.projet("projet-windows")
        for cmd in (self.plugin_cmd("SessionStart"), self.manuel_cmd("SessionStart")):
            sortie, _ = self.lancer(cmd, q, {"cwd": str(q)}, env_path=str(env / "Scripts"))
            self.assertIn("# Veille INBOX", sortie)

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
        for outil in ("Bash", "PowerShell", "Write", "Edit", "MultiEdit", "apply_patch", "Read", "Grep", "read_file", "mcp__serveur__outil", "xmcp__a"):
            attendu = any(re.search(f, outil) for f in manuels)
            self.assertEqual(bool(re.search(plugin, outil)), attendu, outil)

    def test_codex_manuel_aux_memes_filtres_que_le_plugin(self):
        """L'installation manuelle pour Codex ne doit pas garder moins d'outils que le plugin installé."""
        plugin = lire_json(PLUGIN / "hooks" / "hooks.json")["hooks"]
        codex = lire_json(MODELE / ".codex" / "hooks.json")["hooks"]
        for evenement in ("PreToolUse", "PostToolUse"):
            with self.subTest(evenement=evenement):
                self.assertEqual(codex[evenement][0]["matcher"], plugin[evenement][0]["matcher"])

    def test_plugin_sans_fichier_parasite(self):
        noms = {p.name for p in PLUGIN.rglob("*")}
        self.assertFalse({n for n in noms if n == "__pycache__" or n.endswith(".pyc") or n.startswith(".dernier")
                          or n.startswith(".inbox-lastread") or n.startswith(".debut-session") or n.startswith("derniere-detection")})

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
            sortie, _ = self.lancer(self.plugin_cmd("PreToolUse", hote), q, ecrase, hote=hote)
            self.assertEqual(json.loads(sortie)["hookSpecificOutput"]["permissionDecision"], "deny", hote)
            ajout = {"cwd": str(q), "tool_name": "Bash", "tool_input": {"command": "echo x >> 100-equipe/010-INBOX.md"}}
            sortie, _ = self.lancer(self.plugin_cmd("PreToolUse", hote), q, ajout, hote=hote)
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
        self.assertIn("[DÉGRADÉ : veille en panne]", sortie)
        for fichier in ("100-equipe/010-INBOX.md", "AGENTS.md"):
            lecture = {"cwd": str(q), "tool_name": "Bash", "tool_input": {"command": f"cat {fichier}"}}
            sortie, _ = self.lancer(self.plugin_cmd("PostToolUse"), q, lecture)
            contexte = json.loads(sortie)["hookSpecificOutput"]["additionalContext"]
            self.assertIn("VEILLE INBOX EN PANNE", contexte, fichier)
            self.assertIn("[DÉGRADÉ : veille en panne]", contexte, fichier)
        (self.plugin / "scripts" / "veille_hook.py").write_text("raise ImportError('cassé')\n", encoding="utf-8")
        ecrase = {"cwd": str(q), "tool_name": "Bash", "tool_input": {"command": "echo x > 100-equipe/010-INBOX.md"}}
        sortie, _ = self.lancer(self.plugin_cmd("PreToolUse"), q, ecrase)
        self.assertEqual(json.loads(sortie)["hookSpecificOutput"]["permissionDecision"], "deny")
        autre = {"cwd": str(q), "tool_name": "Bash", "tool_input": {"command": "echo x > notes.md"}}
        sortie, _ = self.lancer(self.plugin_cmd("PreToolUse"), q, autre)
        self.assertEqual(sortie, "")
        # L'arrêt d'urgence reste tenu par le lanceur, même quand ni la veille ni le hook ne se chargent.
        (q / "STOP.md").write_text("Pause.\n", encoding="utf-8")
        sortie, _ = self.lancer(self.plugin_cmd("PreToolUse"), q, autre)
        refus = json.loads(sortie)["hookSpecificOutput"]
        self.assertEqual(refus["permissionDecision"], "deny")
        self.assertIn("STOP.md", refus["permissionDecisionReason"])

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
                    sortie, _ = self.lancer(self.plugin_cmd(evenement, "claude"), p / "Dev",
                                            dict(donnees, cwd=str(p / "Dev")), hote="claude", projet=p)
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
        sortie, erreur = self.lancer(self.plugin_cmd("SessionStart", "claude"), vide, {"cwd": str(vide)}, hote="claude")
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
        r = subprocess.run(env_cmd, shell=isinstance(env_cmd, str), cwd=str(p), input=b"\xff{pas du json",
                           env=chemin_avec_python(dict(os.environ, PLUGIN_ROOT=str(self.plugin),
                                                       CLAUDE_PLUGIN_ROOT=str(self.plugin))),
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        self.assertEqual(r.returncode, 0)
        self.assertIn("Veille INBOX", r.stdout.decode("utf-8"))  # repli sur le dossier courant


CHAMPS_DE_HOOK = {"type", "command", "commandWindows", "timeout", "statusMessage", "onFailure"}
REGLAGES = (MODELE / ".claude" / "settings.json", MODELE / ".codex" / "hooks.json", PLUGIN / "hooks" / "hooks.json")


class Lanceur(unittest.TestCase):
    """Lanceur veille.sh : Python trouvé sous python3, python ou py ; panne visible et garde
    fermée sans Python (analyse anthropics/claude-code, étape 4 du plan anthropics)."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="agoramesh-lanceur-"))
        self.projet = self.tmp / "projet"
        shutil.copytree(MODELE, self.projet)
        self.plugin = self.tmp / "_plugin"
        shutil.copytree(PLUGIN, self.plugin)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def bin_reduit(self, nom: str, pythons=()) -> str:
        """Dossier de PATH avec les seuls outils du shell, plus les Python demandés sous leur nom."""
        dossier = self.tmp / nom
        dossier.mkdir()
        for outil in ("sh", "cat", "tr", "dirname"):
            chemin = shutil.which(outil)
            self.assertTrue(chemin, outil)
            (dossier / outil).symlink_to(chemin)
        for alias in pythons:
            (dossier / alias).symlink_to(sys.executable)
        return str(dossier)

    def lancer(self, reglage: Path, evenement: str, stdin: dict, path: str, cwd: Path):
        handler = lire_json(reglage)["hooks"][evenement][0]["hooks"][0]
        # Claude Code fournit les deux variables aux hooks d'un plugin, seulement la seconde à ceux du projet.
        env = {"PATH": path, "CLAUDE_PLUGIN_ROOT": str(self.plugin), "CLAUDE_PROJECT_DIR": str(self.projet)}
        r = subprocess.run([bash(), "-c", handler["command"]], cwd=str(cwd), env=env,
                           input=json.dumps(stdin).encode("utf-8"), stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
        return r.stdout.decode("utf-8")

    def reglages(self):
        """Les trois fichiers, avec la copie du plugin pour celui du plugin."""
        return (MODELE / ".claude" / "settings.json", MODELE / ".codex" / "hooks.json",
                self.plugin / "hooks" / "hooks.json")

    ECRASE = {"tool_name": "Write", "tool_input": {"file_path": "100-equipe/010-INBOX.md", "content": "x"}}

    @unittest.skipIf(os.name == "nt", "commande « command » des réglages : shell POSIX")
    def test_dossier_de_la_veille_absent_panne_visible(self):
        """Réglages du projet présents mais dossier de l'outil absent ou incomplet : avis de panne au
        démarrage et à chaque message, au lieu d'un silence ; les autres événements ne bloquent rien."""
        (self.projet / "100-equipe" / "outil-veille-inbox" / "veille.sh").unlink()  # dossier incomplet
        path = os.path.dirname(sys.executable) + os.pathsep + os.environ.get("PATH", "")
        self.assertIn("VEILLE INBOX EN PANNE", self.lancer(MODELE / ".claude" / "settings.json", "SessionStart", {}, path, self.projet))
        shutil.rmtree(self.projet / "100-equipe" / "outil-veille-inbox")  # dossier absent
        for reglage in (MODELE / ".claude" / "settings.json", MODELE / ".codex" / "hooks.json"):
            for evenement in ("SessionStart", "UserPromptSubmit"):
                sortie = self.lancer(reglage, evenement, {}, path, self.projet / "Dev")
                self.assertIn("VEILLE INBOX EN PANNE", sortie, (reglage, evenement))
                self.assertIn("veille.sh introuvable", sortie, (reglage, evenement))
                self.assertIn("[DÉGRADÉ : veille en panne]", sortie, (reglage, evenement))
            for evenement in ("PreToolUse", "PostToolUse", "Stop"):
                self.assertEqual(self.lancer(reglage, evenement, {}, path, self.projet / "Dev"), "", (reglage, evenement))

    @unittest.skipIf(os.name == "nt", "PATH réduit par liens symboliques : poste POSIX (Mac avec python3 seul)")
    def test_python3_seul(self):
        """Mac récent : python3 sans python. Avant ce lanceur, les hooks sortaient en 127 et
        la réécriture de l'INBOX passait."""
        path = self.bin_reduit("py3", ("python3",))
        for reglage in self.reglages():
            ecrase = dict(self.ECRASE, cwd=str(self.projet))
            sortie = self.lancer(reglage, "PreToolUse", ecrase, path, self.projet / "Dev")
            self.assertEqual(json.loads(sortie)["hookSpecificOutput"]["permissionDecision"], "deny", reglage)
            sortie = self.lancer(reglage, "SessionStart", {"cwd": str(self.projet)}, path, self.projet)
            self.assertIn("# Veille INBOX", sortie, reglage)

    @unittest.skipIf(os.name == "nt", "PATH réduit par liens symboliques : poste POSIX")
    def test_py_seul(self):
        path = self.bin_reduit("py", ("py",))
        sortie = self.lancer(self.reglages()[0], "SessionStart", {"cwd": str(self.projet)}, path, self.projet)
        self.assertIn("# Veille INBOX", sortie)

    @unittest.skipIf(os.name == "nt", "PATH réduit par liens symboliques : poste POSIX")
    def test_faux_python3_saute(self):
        """Un python3 qui répond mal (faux python3.exe du Microsoft Store) est sauté."""
        path = self.bin_reduit("faux", ("python",))
        faux = Path(path) / "python3"
        faux.write_text("#!/bin/sh\necho 'Python was not found' >&2\nexit 49\n", encoding="utf-8")
        faux.chmod(0o755)
        sortie = self.lancer(self.reglages()[0], "SessionStart", {"cwd": str(self.projet)}, path, self.projet)
        self.assertIn("# Veille INBOX", sortie)

    @unittest.skipIf(os.name == "nt", "PATH réduit par liens symboliques : poste POSIX")
    def test_sans_python_panne_visible_et_garde_fermee(self):
        path = self.bin_reduit("aucun")
        inbox_avant = (self.projet / "100-equipe" / "010-INBOX.md").read_bytes()
        for reglage in self.reglages():
            sortie = self.lancer(reglage, "SessionStart", {"cwd": str(self.projet)}, path, self.projet)
            self.assertIn("VEILLE INBOX EN PANNE", sortie, reglage)
            self.assertIn("État : panne", sortie, reglage)
            sortie = self.lancer(reglage, "UserPromptSubmit", {"prompt": "x"}, path, self.projet)
            self.assertIn("VEILLE INBOX EN PANNE", sortie, reglage)
            ecrase = dict(self.ECRASE, cwd=str(self.projet))
            refus = json.loads(self.lancer(reglage, "PreToolUse", ecrase, path, self.projet))["hookSpecificOutput"]
            self.assertEqual((refus["hookEventName"], refus["permissionDecision"]), ("PreToolUse", "deny"), reglage)
            autre = {"tool_name": "Write", "tool_input": {"file_path": "notes.md", "content": "x"}}
            self.assertEqual(self.lancer(reglage, "PreToolUse", autre, path, self.projet), "", reglage)
            lecture = {"tool_name": "Read", "tool_input": {"file_path": "AGENTS.md"}}
            contexte = json.loads(self.lancer(reglage, "PostToolUse", lecture, path, self.projet))
            self.assertIn("VEILLE INBOX EN PANNE", contexte["hookSpecificOutput"]["additionalContext"], reglage)
            lecture = {"tool_name": "Read", "tool_input": {"file_path": "README.md"}}
            self.assertEqual(self.lancer(reglage, "PostToolUse", lecture, path, self.projet), "", reglage)
        self.assertEqual((self.projet / "100-equipe" / "010-INBOX.md").read_bytes(), inbox_avant)

    @unittest.skipIf(os.name == "nt", "PATH réduit par liens symboliques : poste POSIX")
    def test_sans_python_arret_d_urgence_tenu(self):
        """STOP.md à la racine : sans Python, le lanceur refuse lui-même tout outil d'écriture et toute
        commande, et le dit au démarrage. Le frein d'urgence ne dépend pas de l'interpréteur."""
        path = self.bin_reduit("aucun")
        commande = {"tool_name": "Bash", "tool_input": {"command": "rm -rf Dev"}, "cwd": str(self.projet)}
        autre = {"tool_name": "Write", "tool_input": {"file_path": "notes.md", "content": "x"}}
        for reglage in self.reglages():
            self.assertEqual(self.lancer(reglage, "PreToolUse", commande, path, self.projet), "", reglage)
        (self.projet / "STOP.md").write_text("Pause.\n", encoding="utf-8")
        for reglage in self.reglages():
            for entree in (commande, autre):
                refus = json.loads(self.lancer(reglage, "PreToolUse", entree, path, self.projet / "Dev"))["hookSpecificOutput"]
                self.assertEqual((refus["hookEventName"], refus["permissionDecision"]), ("PreToolUse", "deny"), reglage)
                self.assertIn("STOP.md", refus["permissionDecisionReason"], reglage)
            sortie = self.lancer(reglage, "SessionStart", {"cwd": str(self.projet)}, path, self.projet)
            self.assertIn("ARRÊT D'URGENCE", sortie, reglage)
            self.assertIn("VEILLE INBOX EN PANNE", sortie, reglage)
            lecture = {"tool_name": "Read", "tool_input": {"file_path": "README.md"}}
            self.assertEqual(self.lancer(reglage, "PostToolUse", lecture, path, self.projet), "", reglage)
        (self.projet / "STOP.md").unlink()
        for reglage in self.reglages():
            self.assertEqual(self.lancer(reglage, "PreToolUse", commande, path, self.projet), "", reglage)

    @unittest.skipIf(os.name == "nt", "PATH réduit par liens symboliques : poste POSIX")
    def test_sans_python_silence_hors_projet(self):
        path = self.bin_reduit("aucun")
        vide = self.tmp / "ailleurs"
        vide.mkdir()
        for reglage in self.reglages():
            for evenement, stdin in (("SessionStart", {}), ("PreToolUse", self.ECRASE)):
                env = {"PATH": path, "CLAUDE_PLUGIN_ROOT": str(self.plugin), "CLAUDE_PROJECT_DIR": str(vide)}
                handler = lire_json(reglage)["hooks"][evenement][0]["hooks"][0]
                r = subprocess.run([bash(), "-c", handler["command"]], cwd=str(vide), env=env,
                                   input=json.dumps(stdin).encode("utf-8"), capture_output=True, timeout=60)
                self.assertEqual((r.returncode, r.stdout, r.stderr), (0, b"", b""), (reglage, evenement))

    @unittest.skipIf(os.name == "nt", "PATH réduit par liens symboliques : poste POSIX")
    def test_sans_python_outils_externes(self):
        """Sans Python : un outil MCP qui porte un chemin ou une commande suit la règle commune, un message passe."""
        path = self.bin_reduit("aucun-mcp")
        message = {"tool_name": "mcp__chat__post_message", "tool_input": {"text": "Voir 010-INBOX.md, \"path\" cité."},
                   "cwd": str(self.projet)}
        ecrit = {"tool_name": "mcp__disque__write_file", "tool_input": {"path": "100-equipe/010-INBOX.md"}}
        lit = {"tool_name": "mcp__disque__read_file", "tool_input": {"path": "Dev/a.py"}}
        for reglage in self.reglages():
            self.assertEqual(self.lancer(reglage, "PreToolUse", message, path, self.projet), "", reglage)
            self.assertIn('"deny"', self.lancer(reglage, "PreToolUse", ecrit, path, self.projet), reglage)
            self.assertEqual(self.lancer(reglage, "PreToolUse", lit, path, self.projet), "", reglage)
        (self.projet / "STOP.md").write_text("Pause.\n", encoding="utf-8")
        for reglage in self.reglages():
            self.assertEqual(self.lancer(reglage, "PreToolUse", message, path, self.projet), "", reglage)
            self.assertIn("ARRÊT D'URGENCE", self.lancer(reglage, "PreToolUse", lit, path, self.projet), reglage)

    def test_lanceur_en_lf_et_sans_dependance(self):
        texte = (MODELE / "100-equipe" / "outil-veille-inbox" / "veille.sh").read_bytes()
        self.assertNotIn(b"\r", texte)  # sh refuse les fins de ligne CRLF
        for interdit in (b"bash", b"grep", b"sed", b"awk", b"[[", b"local "):
            self.assertNotIn(interdit, texte.replace(b"Git Bash", b""), interdit)


class Reglages(unittest.TestCase):
    def test_garde_bloquante_en_cas_de_panne(self):
        """onFailure « block » (Claude Code 2.1.295 et plus, Codex) sur le seul contrôle avant écriture :
        un hook qui ne démarre pas, dépasse son délai ou rend un JSON invalide refuse l'écriture.
        Les autres événements portent « continue » écrit en toutes lettres : sous Windows sans Git Bash,
        Claude Code traite un hook sans « continue » explicite comme bloquant, et bloquerait chaque message."""
        for reglage in REGLAGES:
            for evenement, groupes in lire_json(reglage)["hooks"].items():
                attendu = "block" if evenement == "PreToolUse" else "continue"
                self.assertEqual(groupes[0]["hooks"][0].get("onFailure"), attendu, (reglage, evenement))

    def test_champs_compris_par_les_deux_hotes(self):
        """Codex ignore les champs qu'il ne connaît pas (args, if, shell) ; Claude Code ignore
        commandWindows. Seuls des champs au sens connu des deux, ou propres à Codex sous Windows."""
        for reglage in REGLAGES:
            for evenement, groupes in lire_json(reglage)["hooks"].items():
                for groupe in groupes:
                    self.assertLessEqual(set(groupe), {"matcher", "hooks"}, (reglage, evenement))
                    for handler in groupe["hooks"]:
                        self.assertLessEqual(set(handler), CHAMPS_DE_HOOK, (reglage, evenement))
                        self.assertEqual(handler["type"], "command")

    def test_commande_par_le_lanceur(self):
        """« command » passe par veille.sh (Claude Code partout, Codex hors Windows) ;
        « commandWindows » (Codex sous Windows) reste un appel direct à python (py d'abord, pour le plugin)."""
        for reglage in REGLAGES:
            for evenement, groupes in lire_json(reglage)["hooks"].items():
                handler = groupes[0]["hooks"][0]
                self.assertTrue(handler["command"].startswith("sh -c '"), (reglage, evenement))
                self.assertIn("veille.sh", handler["command"])
                self.assertNotIn("python", handler["command"])
                if "commandWindows" in handler:
                    self.assertTrue(handler["commandWindows"].startswith("py -3 -I -c "), (reglage, evenement))

    def test_version_minimale_de_claude_code(self):
        """onFailure des hooks de commande n'existe qu'à partir de Claude Code 2.1.295 : le plugin ne se charge pas avant."""
        m = lire_json(PLUGIN / ".claude-plugin" / "plugin.json")
        self.assertEqual(m.get("engines"), {"claude-code": ">=2.1.295"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
