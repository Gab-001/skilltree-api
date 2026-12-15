from slowapi import Limiter
from slowapi.util import get_remote_address

REGISTER_LIMIT = "5/minute"
LOGIN_LIMIT = "10/minute"
INTENTO_LIMIT = "30/minute"
PROGRESO_LIMIT = "30/minute"
DEFAULT_LIMIT = "120/minute"


limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[DEFAULT_LIMIT],
    storage_uri="memory://",
)
