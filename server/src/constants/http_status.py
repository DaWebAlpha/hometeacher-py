from dataclasses import dataclass

@dataclass(frozen=True)
class Http_Status:
    OK:int
    CREATED:int
    BAD_REQUEST:int
    UNAUTHENTICATED:int
    FORBIDDEN:int
    NOT_FOUND:int
    CONFLICT:int
    TOO_MANY_REQUESTS:int
    INTERNAL_SERVER_ERROR:int
