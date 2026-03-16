# CLAUDE.md

This file provides guidance to AI assistants (Claude and others) working with this repository.

## Repository Overview

**Repository:** yakupcemil021-svg/Deneme
**Status:** Fresh repository — no source code has been added yet.

This repository was initialized with a single branch and is awaiting its first meaningful commits. As the project evolves, update this file to reflect the actual codebase structure, tooling, and conventions.

---

## Current State

- No source files, configuration files, or documentation exist yet
- No package manager, build system, or test framework has been configured
- No CI/CD pipeline is set up
- The remote origin is configured and the branch `claude/add-claude-documentation-dMIMr` tracks it

---

## Git Workflow

### Branch Naming
- Feature branches: `feature/<short-description>`
- Bug fixes: `fix/<short-description>`
- Claude-initiated branches: `claude/<short-description>-<session-id>`

### Commit Messages
Use clear, imperative-style commit messages:
```
Add user authentication module
Fix null pointer in data parser
Update README with setup instructions
```

### Pushing Changes
Always push with tracking:
```bash
git push -u origin <branch-name>
```

---

## Development Setup

> **Note:** No language, framework, or tooling has been chosen yet. Update this section once the stack is decided.

Typical setup steps will go here, for example:
```bash
# Install dependencies
# npm install  /  pip install -r requirements.txt  /  etc.

# Run tests
# npm test  /  pytest  /  etc.

# Start development server
# npm run dev  /  python main.py  /  etc.
```

---

## Project Structure

> **Note:** Update this section as source files are added.

```
Deneme/
├── CLAUDE.md          # This file
└── (source files TBD)
```

---

## Conventions for AI Assistants

### Before Making Changes
1. Read relevant existing files before editing them
2. Understand the current structure before adding new files
3. Prefer editing existing files over creating new ones when possible

### Code Quality
- Keep changes minimal and focused on the task
- Do not add unnecessary abstractions, comments, or boilerplate
- Do not introduce security vulnerabilities (SQL injection, XSS, command injection, etc.)
- Follow the language/framework conventions already in use in the project

### File Management
- Never create files speculatively — only create what is needed
- Do not create duplicate utility files or helper modules for one-off use
- Keep the repository tidy: remove temporary or test files after use

### Git Operations
- Commit logical units of work separately
- Always push to the branch specified in the task context
- Never force-push or rewrite shared history without explicit user approval
- Never push to `main`/`master` directly

### What to Update in This File
When the project grows, update the following sections:
- **Repository Overview** — describe the project's purpose
- **Development Setup** — actual install/run/test commands
- **Project Structure** — real directory tree and what each part does
- **Conventions** — language-specific style guides, linting rules, naming conventions
- **Testing** — how to run tests, where test files live, coverage requirements
- **CI/CD** — what pipelines exist and what they check

---

## Contacts and Resources

- **Repository owner:** yakupcemil021-svg
- **Remote:** `http://local_proxy@127.0.0.1:43271/git/yakupcemil021-svg/Deneme`

---

*Last updated: 2026-03-16. Keep this file current as the project evolves.*
