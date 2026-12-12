# Security Policy

## Reporting a vulnerability

Please report a security problem in HomeLab privately rather than in a public issue.

Use [GitHub's private vulnerability reporting](https://github.com/mkane848/HomeLab/security/advisories/new)
(the **Security** tab, then **Report a vulnerability**). It opens a private conversation with the
maintainer where you can share details before a fix ships.

Please include what the problem is, which script or config it affects, and how to reproduce it.

## Scope

In scope: the scripts, profiles, Docker configuration and CI in this repository.

Out of scope: problems in llama.cpp, OpenCode, Docker or other tools this repository installs or
runs, and problems in third-party dependencies with no HomeLab-specific way to exploit them. Please
report those to their own maintainers. Vendored skills under `skills/` and `claude/imports/` come
from upstream projects and keep their own licences.

## Response

This is a personal project maintained on a best-effort basis, with no formal response time. Reports
that could expose an API key, a host on the home network or a credential are handled first.

Only the latest code on `main` is supported.
