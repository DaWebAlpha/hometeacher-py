from fastapi import Request
from fastapi.responses import JSONResponse
from server.src.constants import HTTP_STATUS


def send_response(
    request: Request,
    status_code: int = HTTP_STATUS.OK,
    view: str | None = None,
    data: dict | None = None,
    json_data: dict | None = None,
):
    data_payload = data or {}
    json_payload = json_data or {}
    templates = getattr(request.app.state, "templates", None)
    accept = request.headers.get("accept", "")

    wants_json = "application/json" in accept or "text/html" not in accept

    if wants_json or not view or templates is None:
        return JSONResponse(status_code=status_code, content={**data_payload, **json_payload})

    return templates.TemplateResponse(
        request=request,
        name=view,
        context={**data_payload},
        status_code=status_code,
    )
