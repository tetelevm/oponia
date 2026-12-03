# Service transactions

Use `database.with_commit` on synchronous services owning a complete action.
The first argument must be a `Session` named `session`. Success commits all pending
session changes; any exception, including commit failure, rolls back and re-raises.
The caller owns the session. Returning `None` still commits: reject actions with
exceptions. Routes translate `ActionUnavailableError` into HTTP responses.

Keep helpers undecorated and use `session.flush()` when needed. Do not call
decorated services from each other: an inner commit saves the outer changes too.
