"""FastAPI app creation, logger configuration and main API routes."""

from smarty_doc.core.di import global_injector
from smarty_doc.launcher import create_app

app = create_app(global_injector)
