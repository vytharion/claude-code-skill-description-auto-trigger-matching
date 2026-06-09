---
name: vague_helper
description: A general-purpose helper that does useful things when called.
---

# Vague Helper (anti-pattern)

This skill is deliberately authored as an anti-pattern for step 5. Its
description offers no concrete action verbs, no explicit trigger
phrases, and no scope qualifier. Every content word — `general`,
`purpose`, `helper`, `useful`, `things`, `called` — is a generic
abstraction that does not correspond to any vocabulary a real user
would type into a real prompt.

Because the token-overlap matcher only fires when a prompt and a
description share content words, this anti-pattern is structurally
unable to win against the well-written `greet` and `welcome` skills.
The lesson is not that the matcher penalises vagueness explicitly —
it is that vague descriptions have nothing to overlap WITH, so they
silently fail to trigger on the concrete prompts that real users
actually send.
