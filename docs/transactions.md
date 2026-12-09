# Service transactions

Decorate complete synchronous actions with `database.with_commit`; the first
argument must be a `Session` named `session`, owned by the caller. Success, including
`None`, commits all pending changes; exceptions roll back and re-raise, even on
commit failure. Reject actions with `ActionUnavailableError`; routes map it to HTTP.

Keep helpers undecorated; use `session.flush()` when needed. Do not nest decorated
calls: inner commits save outer changes too.
