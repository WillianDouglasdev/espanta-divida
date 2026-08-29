import os
from typing import Mapping

from fastapi import HTTPException, status

PUBLIC_DEMO_READ_ONLY_MESSAGE = "A demonstração pública é somente leitura."


def is_public_demo_read_only(environ: Mapping[str, str] | None = None) -> bool:
    source = os.environ if environ is None else environ
    return source.get("APP_ENV", "").strip().lower() == "production"


def require_writable_demo() -> None:
    if is_public_demo_read_only():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=PUBLIC_DEMO_READ_ONLY_MESSAGE,
        )
