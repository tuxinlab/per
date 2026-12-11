#!/usr/bin/env bash
# Seed the empty workspace with the README the case asks about.
cat > README.md <<'EOF'
# demo-service

A tiny demo service used as the PER evaluation fixture.

## Install

Clone the repo into the Claude Code skills directory:

    git clone https://example.com/demo.git ~/.claude/skills/per

Or copy the folder manually to `~/.claude/skills/per/`.

## Usage

    python -m pytest tests -q
EOF
