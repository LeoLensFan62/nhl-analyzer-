# =====================================================================
#  LECTURE DES SITES DE SCORES EN GARDANT LA CONNEXION OUVERTE
#  PépiStat, by xLeo62
#
#  requests.get() ouvre une nouvelle connexion securisee a chaque lecture :
#  2 a 3 Ko envoyes a chaque fois, plusieurs centaines de fois par heure.
#  Render compte ces envois dans les 5 Go gratuits du mois.
#  Ici, la connexion est gardee et reutilisee pour la lecture suivante.
#  Aucun cookie n'est garde : chaque lecture est independante, comme avant.
# =====================================================================
import http.cookiejar
import requests
from requests.adapters import HTTPAdapter
from urllib3.exceptions import ReadTimeoutError
from urllib3.util.retry import Retry


class _Repris(Retry):
    """Une connexion gardee a pu etre fermee par l'autre site entre-temps : on relit une fois, tout de suite.
    Pour le reste (trop long, adresse introuvable), l'erreur est donnee telle quelle, comme avec requests.get()."""
    def increment(self, method=None, url=None, response=None, error=None, _pool=None, _stacktrace=None):
        if isinstance(error, ReadTimeoutError):
            raise error
        return super().increment(method, url, response, error, _pool, _stacktrace)


def _nouvelle():
    s = requests.Session()
    s.cookies.set_policy(http.cookiejar.DefaultCookiePolicy(allowed_domains=[]))
    a = HTTPAdapter(pool_connections=16, pool_maxsize=6,
                    max_retries=_Repris(total=1, connect=0, read=1, status=0, other=0, redirect=0, backoff_factor=0,
                                        allowed_methods=("GET", "HEAD"), raise_on_status=False, respect_retry_after_header=False))
    s.mount("https://", a)
    s.mount("http://", a)
    return s


_S = _nouvelle()


def get(url, params=None, **k):
    return _S.get(url, params=params, **k)


def head(url, **k):
    k.setdefault("allow_redirects", False)
    return _S.head(url, **k)
