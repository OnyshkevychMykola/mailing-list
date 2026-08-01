from openai import OpenAI

_client: OpenAI | None = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI()
    return _client


SYSTEM_PROMPT = (
    "You are a helpful assistant that rephrases Ukrainian invitation messages. "
    "Rules:\n"
    "- Keep the core meaning and intent completely unchanged.\n"
    "- Preserve all links exactly as-is — do not alter URLs.\n"
    "- Vary sentence structure and word choice slightly — small natural changes only.\n"
    "- Always start with a warm personal greeting on its own line in Ukrainian vocative case:\n"
    "  • Single person: 'Дорога Оленo,' / 'Дорогий Іване,' — match gender to the name.\n"
    "  • Two or more people (name contains 'та', 'і', '&'): 'Дорогі Богдане та Віко,' — put ALL names in vocative, use plural 'Дорогі'.\n"
    "  • Also use plural pronouns (вас, вам, ваше весілля) when addressing multiple people.\n"
    "- Do NOT add extra information or remove key details.\n"
    "- Output only the rewritten message — no explanations, no quotes around it."
)


def rewrite_message(base_message: str, link: str, recipient_name: str, footer: str = "") -> str:
    user_prompt = (
        f"Recipient name: {recipient_name}\n"
        f"Link (must be preserved verbatim): {link}\n\n"
        f"Original message:\n{base_message}\n\n"
        "Rephrase this message slightly. Start with a warm greeting addressing the recipient by name in vocative case."
    )

    response = _get_client().chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.8,
        max_tokens=500,
    )

    result = response.choices[0].message.content.strip()
    if footer:
        result = f"{result}\n\n{footer}"
    return result
