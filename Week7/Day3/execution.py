from dataclasses import dataclass
from time import monotonic


class DeadlineExceeded(Exception):
    pass


@dataclass(frozen=True)
class ExecutionContext:
    user_id: str
    permissions: frozenset[str]
    request_id: str
    deadline: float


def check_deadline(context: ExecutionContext) -> None:
    if monotonic() > context.deadline:
        raise DeadlineExceeded(f"Request {context.request_id} exceeded its execution deadline.")
