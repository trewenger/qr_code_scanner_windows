import os
from dotenv import load_dotenv

load_dotenv()


def _env_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None or value == "":
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


class Config:
    """ Define system configs here """

    # Where the Flask dev server listens. Use 0.0.0.0 to let other devices on the network connect.
    HOST = os.getenv("HOST") or "127.0.0.1"
    PORT = int(os.getenv("PORT") or 5000)

    # Never enable debug on a network-reachable host: the Werkzeug debugger allows code execution.
    DEBUG = _env_bool("DEBUG", default=False)

    # Browsers only allow camera access on HTTPS or localhost.
    # Either point SSL_CERT/SSL_KEY at a certificate, or set SSL_ADHOC=1 for a throwaway
    # self-signed cert (requires `pip install cryptography`; browsers will show a warning).
    SSL_CERT = os.getenv("SSL_CERT") or ""
    SSL_KEY = os.getenv("SSL_KEY") or ""
    SSL_ADHOC = _env_bool("SSL_ADHOC", default=False)

    @classmethod
    def ssl_context(cls):
        if cls.SSL_CERT and cls.SSL_KEY:
            return (cls.SSL_CERT, cls.SSL_KEY)
        if cls.SSL_ADHOC:
            return "adhoc"
        return None
