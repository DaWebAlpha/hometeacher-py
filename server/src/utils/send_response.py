"""Content-negotiated response helper supporting JSON and Jinja2 templates."""

from fastapi import Request
from fastapi.responses import JSONResponse
from server.src.constants import HTTP_STATUS


def _accept_quality(accept_header: str, target_type: str) -> float:
    """Compute the effective quality weight (``q``) for ``target_type``.

    Follows HTTP content-negotiation specificity rules where exact media types
    override subtype wildcards (``type/*``), which override ``*/*``. Invalid or
    out-of-range ``q`` values are ignored.

    Args:
        accept_header: Raw HTTP ``Accept`` header value.
        target_type: MIME type to score (e.g. ``"text/html"``).

    Returns:
        Effective quality factor in ``[0.0, 1.0]``.
    """
    target_main, target_sub = target_type.split("/", 1)
    best_specificity = -1
    best_q = 0.0

    for part in accept_header.split(","):
        segments = [s.strip().lower() for s in part.split(";") if s.strip()]
        if not segments:
            continue

        media_range = segments[0]
        if "/" not in media_range:
            continue

        main, sub = media_range.split("/", 1)
        if main == target_main and sub == target_sub:
            specificity = 2
        elif main == target_main and sub == "*":
            specificity = 1
        elif main == "*" and sub == "*":
            specificity = 0
        else:
            continue

        q = 1.0
        for param in segments[1:]:
            if param.startswith("q="):
                try:
                    parsed_q = float(param[2:].strip())
                except ValueError:
                    q = -1.0
                    break
                if 0.0 <= parsed_q <= 1.0:
                    q = parsed_q
                else:
                    q = -1.0
                break

        if q < 0.0:
            continue

        if specificity > best_specificity or (specificity == best_specificity and q > best_q):
            best_specificity = specificity
            best_q = q

    return best_q


def send_response(
    request: Request,
    status_code: int = HTTP_STATUS.OK,
    view: str | None = None,
    data: dict | None = None,
    json_data: dict | None = None,
):
    """Return a JSON response or rendered Jinja2 template based on negotiation.

    Defaults to JSON when the ``Accept`` header is missing, ambiguous (``*/*``),
    ties between JSON and HTML, rejects HTML (``q=0``), omits ``view``, or when
    no template engine is attached to ``request.app.state.templates``.

    Args:
        request: Incoming FastAPI/Starlette request.
        status_code: HTTP status code to send.
        view: Template path relative to the configured templates directory.
        data: Shared payload passed to templates and JSON responses.
        json_data: Extra fields merged only into JSON responses.

    Returns:
        A ``JSONResponse`` or ``TemplateResponse``.
    """
    data_payload = data or {}
    json_payload = json_data or {}
    templates = getattr(request.app.state, "templates", None)
    accept = request.headers.get("accept", "")

    html_q = _accept_quality(accept, "text/html")
    json_q = _accept_quality(accept, "application/json")
    wants_json = html_q == 0.0 or json_q >= html_q

    if wants_json or not view or templates is None:
        return JSONResponse(status_code=status_code, content={**data_payload, **json_payload})

    return templates.TemplateResponse(
        request=request,
        name=view,
        context={**data_payload},
        status_code=status_code,
    )
