from dataclasses import dataclass
from enum import Enum
from typing import Iterable
import sqlite3


MAX_SEARCH_NAME_LENGTH = 100


class SearchStatus(str, Enum):
    OK = "ok"
    INVALID_INPUT = "invalid_input"
    NO_RESULTS = "no_results"
    SYSTEM_ERROR = "system_error"


@dataclass(frozen=True)
class AuthenticatedSession:
    """Values established by trusted authentication and authorization code."""

    department_id: int


@dataclass(frozen=True)
class Employee:
    full_name: str
    work_email: str


@dataclass(frozen=True)
class SearchResult:
    status: SearchStatus
    employees: tuple[Employee, ...] = ()


def search_employees(
    conn: sqlite3.Connection,
    session: AuthenticatedSession,
    search_name: str,
    count: int,
) -> SearchResult:
    """Search by name within the department attached to the authenticated session."""

    if not isinstance(search_name, str):
        return SearchResult(SearchStatus.INVALID_INPUT)

    search_name = search_name.strip()
    if not search_name or len(search_name) > MAX_SEARCH_NAME_LENGTH:
        return SearchResult(SearchStatus.INVALID_INPUT)

    # bool is a subclass of int, so reject it explicitly.
    if isinstance(count, bool) or not isinstance(count, int) or not 1 <= count <= 100:
        return SearchResult(SearchStatus.INVALID_INPUT)

    # Escape LIKE metacharacters instead of treating the search as a pattern.
    escaped_name = (
        search_name
        .replace("\\", "\\\\")
        .replace("%", "\\%")
        .replace("_", "\\_")
    )
    pattern = f"%{escaped_name}%"

    sql = """
        SELECT full_name, work_email
        FROM employees
        WHERE department_id = ?
          AND full_name LIKE ? ESCAPE '\'
        ORDER BY full_name, work_email
        LIMIT ?
    """

    try:
        rows = conn.execute(
            sql,
            (session.department_id, pattern, count),
        ).fetchall()
    except sqlite3.Error:
        # Do not log exception text or query parameters here.
        return SearchResult(SearchStatus.SYSTEM_ERROR)

    if not rows:
        return SearchResult(SearchStatus.NO_RESULTS)

    return SearchResult(
        SearchStatus.OK,
        tuple(Employee(full_name=row[0], work_email=row[1]) for row in rows),
    )
