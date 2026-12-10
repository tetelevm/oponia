# Service transactions

Decorate complete synchronous actions with `database.with_commit`; the first
argument must be a caller-owned `Session`. Success commits all pending changes;
exceptions roll back and re-raise, including commit failures.

Service reads return a result or raise `ActionUnavailableError` when unavailable;
empty lists are valid results. Reject unavailable actions with the same exception.
Routes and dependencies translate it to 404; purchase and repair actions use 400.
Invalid request parameters return 422.

Keep helpers undecorated; use `session.flush()` when needed. Do not nest decorated
calls: inner commits save outer changes too.
