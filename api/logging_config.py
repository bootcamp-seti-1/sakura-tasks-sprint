import contextvars
import logging
import os
import sys

# ID permintaan yang sedang diproses; "-" bila di luar permintaan.
request_id_var = contextvars.ContextVar("request_id", default="-")

FORMAT = "%(asctime)s %(levelname)-8s %(name)s [%(request_id)s] | %(message)s"


class FilterRequestId(logging.Filter):
    def filter(self, record):
        record.request_id = request_id_var.get()
        return True


def setup_logging():
    """Siapkan logger 'sakura'. Aman dipanggil berkali-kali."""
    logger = logging.getLogger("sakura")
    logger.setLevel(os.environ.get("LOG_LEVEL", "INFO").upper())
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter(FORMAT))
        handler.addFilter(FilterRequestId())
        logger.addHandler(handler)
    return logger