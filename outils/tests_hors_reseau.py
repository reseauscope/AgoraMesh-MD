"""Test de l'avion : les cas de test de la veille, du plugin et des skills passent sans réseau.

La veille de l'INBOX ne doit rien envoyer hors du poste. Ce test le prouve : il rejoue chaque
suite avec la garde outils/hors_reseau/sitecustomize.py, qui refuse et consigne toute tentative
de sortie réseau, y compris dans les sous-processus. Il échoue si une suite échoue sous la garde,
ou si une seule tentative est consignée, même rattrapée par le code. Il vérifie d'abord que la
garde mord. Bibliothèque standard seule, comme la veille.

Limite : la garde se charge par PYTHONPATH, qu'un sous-processus lancé en « python -I » (les hooks du
plugin et de Codex) ne lit pas. Ces sous-processus sont couverts par la passe sous bac à sable de la CI
(outils/essai_bac_a_sable.py, réseau fermé par le système), pas par ce test.

  python -B outils/tests_hors_reseau.py
"""
import os
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
GARDE = RACINE / "outils" / "hors_reseau"
SUITES = (
    (RACINE / "AgoraMesh-MD", "100-equipe/outil-veille-inbox/tests_veille.py"),
    (RACINE / "AgoraMesh-MD", "100-equipe/outil-veille-inbox/tests_sessions_et_trace.py"),
    (RACINE, "outils/tests_suivi_avancement.py"),
    (RACINE, "outils/tests_skills.py"),
    (RACINE, "outils/tests_plugin.py"),
    (RACINE, "outils/tests_agents_md.py"),
    (RACINE, "outils/tests_verifier_handoff.py"),
)


def env_garde(trace):
    chemin = os.pathsep.join(p for p in (str(GARDE), os.environ.get("PYTHONPATH", "")) if p)
    return dict(os.environ, PYTHONPATH=chemin, AGORAMESH_TRACE_RESEAU=str(trace),
                PYTHONIOENCODING="utf-8", PYTHONUTF8="1")


def main() -> int:
    print(f"Python {sys.version}")
    print(f"Interpréteur : {sys.executable}")
    print(f"Système : {platform.platform()}")
    echecs = []
    with tempfile.TemporaryDirectory() as tmp:
        trace = Path(tmp) / "tentatives-reseau.txt"
        env = env_garde(trace)
        # 1. La garde mord : une connexion et une résolution de nom sont refusées et consignées.
        sonde = ("import socket\n"
                 "for essai in (lambda: socket.create_connection(('192.0.2.1', 80), timeout=1),\n"
                 "              lambda: socket.getaddrinfo('example.org', 443)):\n"
                 "    try:\n        essai()\n    except OSError as e:\n"
                 "        assert 'hors réseau' in str(e), e\n"
                 "    else:\n        raise SystemExit('sortie réseau non refusée')\n")
        p = subprocess.run([sys.executable, "-B", "-c", sonde], env=env, capture_output=True,
                           text=True, encoding="utf-8")
        consigne = trace.read_text(encoding="utf-8") if trace.exists() else ""
        if p.returncode != 0 or consigne.count("\n") < 2:
            echecs.append(f"la garde ne mord pas : code {p.returncode}, {p.stderr[-300:]}, trace {consigne!r}")
        else:
            print("OK  la garde refuse et consigne une connexion et une résolution de nom")
        trace.unlink(missing_ok=True)
        # 2. Chaque suite passe sous la garde, sans aucune tentative consignée.
        for dossier, suite in SUITES:
            p = subprocess.run([sys.executable, "-B", suite], cwd=str(dossier), env=env,
                               capture_output=True, text=True, encoding="utf-8")
            consigne = trace.read_text(encoding="utf-8") if trace.exists() else ""
            trace.unlink(missing_ok=True)
            fin = ((p.stdout.strip() or p.stderr.strip()).splitlines() or [""])[-1]
            if p.returncode != 0:
                echecs.append(f"{suite} échoue hors réseau (code {p.returncode}) : {p.stdout[-600:]}{p.stderr[-600:]}")
            elif consigne:
                echecs.append(f"{suite} a tenté une sortie réseau :\n{consigne}")
            else:
                print(f"OK  {suite} hors réseau : {fin}")
    for e in echecs:
        print(f"ÉCHEC  {e}")
    print(f"\n{len(SUITES) + 1 - len(echecs)}/{len(SUITES) + 1} contrôles réussis")
    return 1 if echecs else 0


if __name__ == "__main__":
    sys.exit(main())
