from __future__ import annotations


POSITIVE_GREET_PROMPTS: tuple[str, ...] = (
    "Can you say hello to my new teammate?",
    "Please greet Maria warmly before the meeting starts.",
    "Open the conversation with a friendly hello.",
    "Send a quick greeting to the channel.",
)

POSITIVE_WELCOME_PROMPTS: tuple[str, ...] = (
    "Welcome the new hire to our team.",
    "Open a warm onboarding conversation for our newcomer.",
    "Greet our newest team member as they onboard.",
)

PREVIOUSLY_AMBIGUOUS_PROMPTS: tuple[str, ...] = (
    "Can you say hello to my new teammate?",
    "Open the conversation with a friendly hello.",
)

PREVIOUSLY_AMBIGUOUS_PROMPT_RESOLUTIONS: tuple[tuple[str, str], ...] = (
    ("Can you say hello to my new teammate?", "greet"),
    ("Open the conversation with a friendly hello.", "greet"),
)

NEGATIVE_PROMPTS: tuple[str, ...] = (
    "What is the weather tomorrow in Tokyo?",
    "Compile the Rust binary and run the integration suite.",
    "Explain how TCP congestion control reacts to packet loss.",
    "Refactor the invoice service to use dependency injection.",
)

ANTI_PATTERN_SKILL_NAMES: frozenset[str] = frozenset({
    "vague_helper",
    "broad_handler",
    "buzzword_skill",
})

CONCRETE_POSITIVE_PROMPTS: tuple[str, ...] = (
    POSITIVE_GREET_PROMPTS + POSITIVE_WELCOME_PROMPTS
)
