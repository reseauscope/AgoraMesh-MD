"""Garde « hors réseau » chargée par outils/tests_hors_reseau.py, jamais par un poste d'équipe.

Python importe ce module au démarrage quand son dossier est dans PYTHONPATH : tout interpréteur
lancé par les cas de test (sous-processus et commandes des hooks compris) en hérite. Chaque
tentative de sortie réseau (résolution de nom, connexion, envoi) est refusée par une OSError et
inscrite dans le fichier nommé par AGORAMESH_TRACE_RESEAU, pour qu'une tentative dont l'erreur
serait avalée par le code reste visible. Les sockets locaux (AF_UNIX) restent permis.
"""
import os
import socket
import sys

_TRACE = os.environ.get("AGORAMESH_TRACE_RESEAU")


def _refuser(quoi):
    def garde(*args, **kwargs):
        if args and isinstance(args[0], socket.socket) and getattr(socket, "AF_UNIX", None) == args[0].family:
            return _origines[quoi](*args, **kwargs)
        if _TRACE:
            try:
                with open(_TRACE, "a", encoding="utf-8") as f:
                    f.write(f"{quoi} {args[1:] if args and isinstance(args[0], socket.socket) else args} "
                            f"depuis {sys.argv[0] or '-c'}\n")
            except OSError:
                pass
        raise OSError(f"hors réseau : {quoi} refusé par outils/hors_reseau/sitecustomize.py")
    return garde


_origines = {
    "connect": socket.socket.connect,
    "connect_ex": socket.socket.connect_ex,
    "sendto": socket.socket.sendto,
}
socket.socket.connect = _refuser("connect")
socket.socket.connect_ex = _refuser("connect_ex")
socket.socket.sendto = _refuser("sendto")
socket.getaddrinfo = _refuser("getaddrinfo")
socket.gethostbyname = _refuser("gethostbyname")
socket.create_connection = _refuser("create_connection")
