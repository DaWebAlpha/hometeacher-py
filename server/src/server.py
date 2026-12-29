"""Uvicorn server entrypoint.

Run from the ``hometeacher-py`` directory as a module so ``server.py`` does not
shadow the top-level ``server`` package on ``sys.path``::

    python -m server.src.server
"""

import uvicorn
from server.src.config import config

PORT = config.port

if __name__ == "__main__":
    # Import string is required by Uvicorn when auto-reload is enabled.
    uvicorn.run(
        "server.src.app:app",
        host="127.0.0.1",
        port=PORT,
        reload=True,
    )
