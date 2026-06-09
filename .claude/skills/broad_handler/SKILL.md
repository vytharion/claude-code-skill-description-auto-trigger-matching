---
name: broad_handler
description: Handles any kind of input across many situations and contexts.
---

# Broad Handler (anti-pattern)

The second anti-pattern leans on the opposite failure mode: instead
of being too vague, it claims to be too BROAD. The description
asserts coverage over "any kind of input" and "many situations and
contexts", but every content word — `handles`, `any`, `kind`,
`input`, `across`, `many`, `situations`, `contexts` — is a meta-term
about scope rather than a token describing what the skill DOES.

Real user prompts almost never contain meta-terms like `kind`,
`situations`, or `contexts`. So a description built entirely out of
them cannot win the token-overlap competition — there is nothing
concrete for the matcher to latch onto.

This is the second negative control for step 5: it demonstrates that
"claims broad coverage" is not the same as "wins broad coverage" when
the underlying ranker is keyword-driven.
