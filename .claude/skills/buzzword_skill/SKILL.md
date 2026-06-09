---
name: buzzword_skill
description: An intelligent, smart, advanced solution leveraging cutting-edge capabilities to deliver value.
---

# Buzzword Skill (anti-pattern)

The third anti-pattern is the marketing-deck failure mode: every
content word is a buzzword (`intelligent`, `smart`, `advanced`,
`solution`, `leveraging`, `cutting`, `edge`, `capabilities`,
`deliver`, `value`) and none of them name an operation a user would
request.

The description reads as confident and rich, but the token-overlap
matcher does not reward register — it rewards vocabulary that
intersects with the user's prompt. Users do not type "leverage
cutting-edge capabilities"; they type "say hello", "welcome the new
hire", or "compile the binary". So this skill, like the other two
anti-patterns, sits at score 0 on every concrete prompt in the test
corpus.

This is the third negative control: an explicit refutation of the
intuition that "more impressive-sounding wording" yields better
auto-trigger behaviour.
