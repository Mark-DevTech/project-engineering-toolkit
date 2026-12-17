"""Synthetic work boundaries for the legacy documentation example."""


def dispatch_work(role: str, item: str) -> str:
    if role != 'operator':
        raise PermissionError('operator role required')
    return item


def collect_work(completed: list[str]) -> list[str]:
    return list(completed)
