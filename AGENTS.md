# Agent instructions

## Language

- Use English for all project text. Chat may use the user's language.

## Approach

- Consider the whole project when answering questions or making changes.
- Ignore editor-provided open files and selections unless the user explicitly
  asks to use them.
- Understand the goal, existing code, and consequences before editing.
- Challenge incorrect or needlessly complex proposals: explain the issue and
  suggest a better approach when available.
- Keep changes small and code straightforward; add abstractions only as needed.

## Formatting

- Limit source code and Markdown lines to 88 characters.

## Documentation

- Write minimal, concrete documentation for AI coding agents, split by topic
  and consistent with the code.

## Tests

- Keep tests minimal: cover meaningful behavior and failures; avoid duplicates
  and tests that mirror the implementation.

## Exceptions

- Reuse exceptions unless technically unsuitable. Keep shared exceptions in
  `backend/game/exceptions.py`; new ones must be general-purpose. Do not define
  action-specific exception classes in services or routes.

## Image imports

- When asked to move images, convert from `temp/` to WebP in the appropriate
  project directory. Start at quality 85; reduce size while preserving visual
  quality, dimensions, and transparency.
- Update references and verify conversions before deleting originals from `temp/`.

## Database migrations

- Create migrations only on explicit request, including after model changes.

## Running the project

- Follow `docs/launch.md` when asked to run the project. If empty or incomplete,
  explain what is missing before proceeding.
