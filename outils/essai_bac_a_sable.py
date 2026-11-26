"""Essai du bac à sable : la veille et ses cas de test tournent confinés par le système.

Le test de l'avion (tests_hors_reseau.py) prouve, de l'intérieur de Python, que la veille
n'ouvre aucune connexion. Cet essai le prouve de l'extérieur, au niveau du système, et prouve
en plus ce que le plugin annonce : dans un projet, la veille n'écrit que dans
100-equipe/outil-veille-inbox/. Il lance la veille et les suites du test de l'avion sous sandbox-runtime
(« srt », https://github.com/anthropics/sandbox-runtime, gratuit, licence Apache 2.0), le bac à
sable d'Anthropic sur lequel repose celui de Claude Code : réseau entièrement fermé, écriture
permise dans un seul dossier, tout le reste en lecture seule.

srt n'est PAS une dépendance du modèle : c'est un paquet Node que seul cet essai utilise, en
CI (job « bac-a-sable » de .github/workflows/tests.yml) ou sur un poste qui l'a installé. Sans
srt, l'essai se dit sauté et sort avec 0 ; avec --exiger, il échoue. Linux (bubblewrap et socat)
et macOS seulement : sous Windows, srt est en alpha et demande un compte local créé en
administrateur, l'essai est donc sauté.

  python -B outils/essai_bac_a_sable.py            # sauté si srt est absent
  python -B outils/essai_bac_a_sable.py --exiger   # échoue si srt est absent (CI)

Étapes : 1) la garde mord (une connexion et une écriture hors du dossier permis échouent,
une écriture dans le dossier permis réussit) ; 2) la veille tourne sur une copie du modèle,
écriture permise dans outil-veille-inbox/ seul, sans panne ; puis, écriture permise dans toute la
copie, aucun fichier hors d'outil-veille-inbox/ ne change ; 3) les suites du test de l'avion passent, écriture permise dans un dossier temporaire seul, le
dépôt restant en lecture seule. Bibliothèque standard seule, comme la veille.
"""
import argparse
import hashlib
import json
import os
import platform
import shlex
import shutil
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
MODELE = RACINE / "AgoraMesh-MD"
VEILLE = Path("100-equipe") / "outil-veille-inbox"
sys.path.insert(0, str(RACINE / "outils"))
from tests_hors_reseau import SUITES  # noqa: E402  les mêmes suites que le test de l'avion
PANNE = ("VEILLE INBOX EN PANNE", "veille INBOX indisponible")


def reglages(dossier: Path, nom: str, ecriture: list) -> Path:
    """Réglages srt : aucun domaine permis (réseau fermé), écriture dans `ecriture` seulement."""
    chemin = dossier / f"srt-{nom}.json"
    chemin.write_text(json.dumps({
        "network": {"allowedDomains": [], "deniedDomains": []},
        "filesystem": {"denyRead": [], "allowWrite": [str(p) for p in ecriture], "denyWrite": []},
    }, indent=2), encoding="utf-8")
    return chemin


def confine(srt: str, regl: Path, argv: list, cwd: Path, env: dict, entree: str = ""):
    commande = " ".join(shlex.quote(a) for a in argv)
    return subprocess.run([srt, "--settings", str(regl), "-c", commande], cwd=str(cwd), env=env,
                          input=entree, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=600)


def empreintes(dossier: Path) -> dict:
    return {p.relative_to(dossier).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(dossier.rglob("*")) if p.is_file()}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--exiger", action="store_true", help="échouer si srt est absent")
    args = ap.parse_args()
    print(f"Python {sys.version}")
    print(f"Système : {platform.platform()}")
    srt = os.environ.get("AGORAMESH_SRT") or shutil.which("srt")
    if os.name == "nt" or not srt:
        motif = "Windows (srt y est en alpha)" if os.name == "nt" else "srt introuvable"
        print(f"Essai du bac à sable sauté : {motif}.")
        return 1 if args.exiger else 0
    version = subprocess.run([srt, "--version"], capture_output=True, text=True)
    print(f"srt : {srt} {version.stdout.strip()}")

    echecs = []
    py = sys.executable
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp).resolve()
        projet, temporaire = tmp / "projet", tmp / "temp"
        shutil.copytree(MODELE, projet, ignore=shutil.ignore_patterns(
            ".inbox-lastread*", "derniere-detection*", ".dernier-rappel-*", "__pycache__"))
        temporaire.mkdir()
        outil = projet / VEILLE
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1",
                   TMPDIR=str(temporaire), TEMP=str(temporaire), TMP=str(temporaire))
        regl_veille = reglages(tmp, "veille", [outil])
        regl_suites = reglages(tmp, "suites", [temporaire])

        # 1) La garde mord : sans cela, un essai vert ne prouverait rien.
        temoin = projet / "ecriture-interdite.txt"
        # Chaque sonde écrit « DÉMARRÉ » avant d'agir et « REFUSÉ » si l'action lève une erreur :
        # un refus ne compte que si Python a bien tourné dans le bac à sable (srt qui ne démarre
        # pas, faute d'une dépendance, échoue aussi, mais ne prouve rien).
        def sonde(action):
            return [py, "-c", "import socket, sys\nprint('DÉMARRÉ', flush=True)\ntry:\n    "
                    + action + "\nexcept OSError as e:\n    print('REFUSÉ', type(e).__name__); sys.exit(3)"]
        # Écoute ouverte hors du bac à sable, sur la boucle locale : aucune connexion ne quitte le
        # poste, et le contrôle est probant même sans réseau ou derrière un proxy.
        ecoute = socket.socket()
        ecoute.bind(("127.0.0.1", 0))
        ecoute.listen(8)
        port = ecoute.getsockname()[1]
        connexion = f"socket.create_connection(('127.0.0.1', {port}), timeout=5).close()"
        controles = (
            ("Python démarre dans le bac à sable", sonde("pass"), True),
            ("une connexion sortante est refusée", sonde(connexion), False),
            ("une écriture hors du dossier permis est refusée",
             sonde(f"open({str(temoin)!r}, 'w').write('x')"), False),
            ("une écriture dans le dossier permis réussit",
             sonde(f"open({str(outil / 'essai-bac-a-sable.tmp')!r}, 'w').write('x')"), True),
        )
        for nom, argv, permis in controles:
            r = confine(srt, regl_veille, argv, projet, env)
            demarre = "DÉMARRÉ" in r.stdout
            ok = demarre and (r.returncode == 0 if permis else (r.returncode == 3 and "REFUSÉ" in r.stdout))
            print(f"{'OK  ' if ok else 'ÉCHEC'} garde : {nom} (code {r.returncode})")
            if not ok:
                echecs.append(f"garde : {nom}")
                print((r.stdout + r.stderr)[-1500:])
        # Le refus de la connexion ne prouve quelque chose que si elle passe hors du bac à sable.
        libre = subprocess.run(sonde(connexion), capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=60, env=env)
        ecoute.close()
        if libre.returncode == 0:
            print("OK   garde : la même connexion passe hors du bac à sable")
        else:
            echecs.append("garde : la connexion échoue aussi hors du bac à sable, refus non probant")
            print("ÉCHEC garde : la connexion échoue aussi hors du bac à sable : refus non probant")
            print((libre.stdout + libre.stderr)[-800:])
        if temoin.exists():
            echecs.append("garde : le fichier interdit a été écrit")
        (outil / "essai-bac-a-sable.tmp").unlink(missing_ok=True)
        if echecs:
            print("La garde ne mord pas : essai arrêté.")
            return 1

        # 2) La veille, confinée : écriture dans outil-veille-inbox/ seule, sans panne.
        avant = {k: v for k, v in empreintes(projet).items() if not k.startswith(VEILLE.as_posix() + "/")}
        lecture = json.dumps({"tool_name": "Read", "tool_input": {"file_path": "100-equipe/010-INBOX.md"}})
        reecriture = json.dumps({"tool_name": "Write", "tool_input": {
            "file_path": "100-equipe/010-INBOX.md", "content": "effacé"}})
        hooks = (("demarrage", "{}"), ("message", "{}"), ("lecture", lecture), ("ecriture", reecriture))
        # Les hooks du modèle (copiés dans le projet) et ceux du plugin (lancés depuis son dossier,
        # hors du projet, qui trouvent le projet depuis le dossier courant).
        lanceurs = (("modèle", ["sh", str(outil / "veille.sh"), "--ide", "claude"]),
                    ("plugin", ["sh", str(RACINE / "plugins" / "agoramesh" / "scripts" / "veille.sh")]))
        for origine, lanceur in lanceurs:
            for evenement, entree in hooks:
                r = confine(srt, regl_veille, lanceur + ["--evenement", evenement], projet, env, entree)
                sortie = r.stdout + r.stderr
                ok = r.returncode == 0 and not any(m in sortie for m in PANNE)
                if evenement == "demarrage":
                    ok = ok and "Veille INBOX" in r.stdout
                if evenement == "ecriture":
                    ok = ok and '"permissionDecision": "deny"' in r.stdout
                print(f"{'OK  ' if ok else 'ÉCHEC'} veille confinée ({origine}) : {evenement} (code {r.returncode})")
                if not ok:
                    echecs.append(f"veille ({origine}) : {evenement}")
                    print(sortie[-1500:])
        if not list(outil.glob(".inbox-lastread*")):
            echecs.append("veille : pointeur de lecture absent")
            print("ÉCHEC la veille n'a pas posé son pointeur de lecture dans outil-veille-inbox/")

        # 2 bis) Les mêmes hooks, écriture permise dans toute la copie, réseau toujours fermé :
        # si la veille écrivait ailleurs (même en taisant l'erreur), la passe confinée ne le
        # verrait pas, celle-ci si.
        regl_large = reglages(tmp, "veille-large", [projet])
        for origine, lanceur in lanceurs:
            for evenement, entree in hooks:
                confine(srt, regl_large, lanceur + ["--evenement", evenement], projet, env, entree)
        apres = {k: v for k, v in empreintes(projet).items() if not k.startswith(VEILLE.as_posix() + "/")}
        if apres != avant:
            change = sorted(set(avant.items()) ^ set(apres.items()))
            echecs.append("veille : fichiers changés hors d'outil-veille-inbox/")
            print(f"ÉCHEC fichiers écrits hors d'outil-veille-inbox/ : {[c[0] for c in change[:10]]}")
        else:
            print("OK   veille, écriture permise partout : aucun fichier changé hors d'outil-veille-inbox/")

        # 2 ter) Aucun droit d'écriture : la veille le dit (« fichier de la veille non écrit »)
        # au lieu de rendre « ok » avec un pointeur qui n'avance jamais.
        regl_aucune = reglages(tmp, "veille-aucune", [])
        r = confine(srt, regl_aucune, lanceurs[0][1] + ["--evenement", "demarrage"], projet, env, "{}")
        ok = r.returncode == 0 and "fichier de la veille non écrit" in r.stdout
        print(f"{'OK  ' if ok else 'ÉCHEC'} veille sans droit d'écriture : l'alerte se voit (code {r.returncode})")
        if not ok:
            echecs.append("veille : écriture impossible passée sous silence")
            print((r.stdout + r.stderr)[-1500:])

        # 2 quater) --etat, qui n'écrit rien, voit lui aussi un dossier de la veille en lecture seule
        # (code 1, alerte nommée) ; avec le droit d'écriture, cette alerte n'y est pas.
        etat = [py, "-B", str(outil / "veille_inbox.py"), "--ide", "claude", "--etat"]
        for regl, attendu in ((regl_aucune, True), (regl_veille, False)):
            r = confine(srt, regl, etat, projet, env)
            try:
                alertes = json.loads(r.stdout).get("alertes", [])
            except ValueError:
                alertes = None
            vu = alertes is not None and "fichier de la veille non écrit" in alertes
            ok = alertes is not None and vu == attendu and (r.returncode == 1 if attendu else r.returncode in (0, 1))
            cas = "sans droit d'écriture : alerte" if attendu else "avec droit d'écriture : pas d'alerte d'écriture"
            print(f"{'OK  ' if ok else 'ÉCHEC'} --etat {cas} (code {r.returncode})")
            if not ok:
                echecs.append(f"--etat {cas}")
                print((r.stdout + r.stderr)[-1500:])

        # 3) Les suites du test de l'avion, confinées : écriture dans un dossier temporaire seul.
        for cwd, suite in SUITES:
            r = confine(srt, regl_suites, [py, "-B", str(cwd / suite)], cwd, env)
            ok = r.returncode == 0
            print(f"{'OK  ' if ok else 'ÉCHEC'} suite confinée : {suite} (code {r.returncode})")
            if not ok:
                echecs.append(f"suite : {suite}")
                print((r.stdout + r.stderr)[-3000:])

    if echecs:
        print(f"\n{len(echecs)} échec(s) sous le bac à sable : " + " ; ".join(echecs))
        return 1
    print("\nBac à sable : la veille et les suites passent, réseau fermé et écriture confinée.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
