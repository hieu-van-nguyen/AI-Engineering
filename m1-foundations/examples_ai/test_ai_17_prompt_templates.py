"""Prompt templates for LLM applications: formatting, few-shot, chat messages, RAG prompts.

AI Examples 161-170.

Run with: pytest m1-foundations/examples_ai/test_ai_17_prompt_templates.py -q
"""

import dataclasses
import hashlib
import re
import textwrap
from string import Template
from typing import Literal, TypedDict, cast

import pytest


# AI Example 161: string.Template and str.format produce the same prompt
def render_template(template: str, **values: object) -> str:
    """`$name` style placeholders (string.Template)."""
    return Template(template).substitute(values)


def render_format(template: str, **values: object) -> str:
    """`{name}` style placeholders (str.format)."""
    return template.format(**values)


def test_161_template_and_format() -> None:
    a = render_template("Summarise $text in $n bullets.", text="the report", n=3)
    b = render_format("Summarise {text} in {n} bullets.", text="the report", n=3)
    assert a == b == "Summarise the report in 3 bullets."
    # ${name} lets a placeholder touch following letters
    assert render_template("${unit}s", unit="token") == "tokens"
    # str.format supports format specs; Template does not
    assert render_format("temp={t:.1f}", t=0.7234) == "temp=0.7"


# AI Example 162: Missing variables raise KeyError (or stay visible with safe_substitute)
def render_safe(template: str, **values: object) -> str:
    """Leave unknown placeholders untouched instead of failing."""
    return Template(template).safe_substitute(values)


def test_162_missing_variable_errors() -> None:
    # A forgotten variable should fail loudly, not send "$n" to the model
    with pytest.raises(KeyError, match="n"):
        render_template("Write $n words about $topic.", topic="cats")
    with pytest.raises(KeyError, match="topic"):
        render_format("Write {n} words about {topic}.", n=5)
    assert render_safe("Write $n words about $topic.", topic="cats") == "Write $n words about cats."


# AI Example 163: Few-shot prompt builder
def build_few_shot(instruction: str, examples: list[tuple[str, str]], query: str) -> str:
    """Instruction, worked examples, then the new input with an open 'Output:' slot."""
    blocks = [instruction]
    blocks += [f"Input: {x}\nOutput: {y}" for x, y in examples]
    blocks.append(f"Input: {query}\nOutput:")
    return "\n\n".join(blocks)


def test_163_few_shot_prompt() -> None:
    prompt = build_few_shot(
        "Classify the sentiment.",
        [("I love it", "positive"), ("Terrible", "negative")],
        "Not bad at all",
    )
    assert prompt.startswith("Classify the sentiment.")
    assert prompt.count("Input:") == 3  # two examples plus the query
    assert prompt.endswith("Input: Not bad at all\nOutput:")  # the model continues from here
    assert prompt.index("I love it") < prompt.index("Terrible") < prompt.index("Not bad")


# AI Example 164: Chat message list with system/user/assistant roles
class Message(TypedDict):
    role: Literal["system", "user", "assistant"]
    content: str


ROLES = {"system", "user", "assistant"}


def make_message(role: str, content: str) -> Message:
    if role not in ROLES:
        raise ValueError(f"invalid role {role!r}; expected one of {sorted(ROLES)}")
    return {"role": cast(Literal["system", "user", "assistant"], role), "content": content}


def build_messages(system: str, history: list[tuple[str, str]], user: str) -> list[Message]:
    """OpenAI-style message list: system prompt, past (user, assistant) turns, new user turn."""
    messages = [make_message("system", system)]
    for past_user, past_assistant in history:
        messages.append(make_message("user", past_user))
        messages.append(make_message("assistant", past_assistant))
    messages.append(make_message("user", user))
    return messages


def test_164_chat_message_list() -> None:
    messages = build_messages("Be brief.", [("Hi", "Hello!")], "What is RAG?")
    assert [m["role"] for m in messages] == ["system", "user", "assistant", "user"]
    assert messages[-1] == {"role": "user", "content": "What is RAG?"}
    with pytest.raises(ValueError, match="invalid role"):
        make_message("robot", "beep")


# AI Example 165: Escaping literal braces and dollar signs
def test_165_escaping_braces() -> None:
    # Prompts often show a JSON schema, whose braces clash with str.format
    template = 'Reply as JSON: {{"answer": "{answer}"}}'
    assert template.format(answer="42") == 'Reply as JSON: {"answer": "42"}'
    with pytest.raises(KeyError):
        'Reply as JSON: {"answer": "{answer}"}'.format(answer="42")  # unescaped braces
    # string.Template escapes with a doubled dollar sign instead
    assert Template("Cost: $$$price").substitute(price="5") == "Cost: $5"
    # Braces are harmless for Template, a good fit for JSON-heavy prompts
    assert Template('{"q": "$q"}').substitute(q="hi") == '{"q": "hi"}'


# AI Example 166: Truncating context to a budget
def fit_context(docs: list[str], budget: int, sep: str = "\n\n") -> list[str]:
    """Keep leading documents while the joined context stays within `budget` characters."""
    kept: list[str] = []
    used = 0
    for doc in docs:
        cost = len(doc) + (len(sep) if kept else 0)
        if used + cost > budget:
            break  # docs are assumed ranked by relevance, so stop at the first misfit
        kept.append(doc)
        used += cost
    return kept


def test_166_truncate_context_to_budget() -> None:
    docs = ["a" * 10, "b" * 10, "c" * 10]
    kept = fit_context(docs, budget=25)
    assert kept == docs[:2]
    assert len("\n\n".join(kept)) == 22 <= 25
    assert fit_context(docs, budget=100) == docs
    assert fit_context(docs, budget=5) == []  # even the best document may not fit


# AI Example 167: Prompt versioning via frozen dataclass and content hash
@dataclasses.dataclass(frozen=True)
class PromptVersion:
    name: str
    version: int
    template: str

    @property
    def fingerprint(self) -> str:
        """Short content hash, so logs can say exactly which prompt text was used."""
        return hashlib.sha256(self.template.encode("utf-8")).hexdigest()[:12]


def test_167_prompt_versioning_hash() -> None:
    v1 = PromptVersion("summarise", 1, "Summarise: $text")
    same = PromptVersion("summarise", 2, "Summarise: $text")
    edited = PromptVersion("summarise", 3, "Summarise:  $text")  # one extra space
    assert v1.fingerprint == same.fingerprint  # hash depends on the text, not the label
    assert v1.fingerprint != edited.fingerprint  # any edit changes the hash
    assert len(v1.fingerprint) == 12
    assert re.fullmatch(r"[0-9a-f]{12}", v1.fingerprint)
    with pytest.raises(dataclasses.FrozenInstanceError):
        v1.version = 5  # type: ignore[misc]


# AI Example 168: RAG prompt with numbered sources
def render_rag_prompt(question: str, sources: list[tuple[str, str]]) -> str:
    """Number each (title, text) source so the model can cite it as [1], [2], ..."""
    lines = [f"[{i}] {title}: {text}" for i, (title, text) in enumerate(sources, start=1)]
    return (
        "Answer using only the sources below. Cite them like [1].\n\n"
        + "\n".join(lines)
        + f"\n\nQuestion: {question}\nAnswer:"
    )


def test_168_rag_prompt_numbered_sources() -> None:
    prompt = render_rag_prompt(
        "Capital of France?",
        [("Geo", "Paris is the capital."), ("Food", "Cheese is popular.")],
    )
    assert re.findall(r"^\[(\d+)\]", prompt, flags=re.MULTILINE) == ["1", "2"]
    assert "[1] Geo: Paris is the capital." in prompt
    assert prompt.endswith("Question: Capital of France?\nAnswer:")


# AI Example 169: Conditional prompt sections without a template engine
def build_prompt(
    task: str,
    context: str | None = None,
    examples: list[str] | None = None,
    constraints: list[str] | None = None,
) -> str:
    """Include optional sections only when they have content."""
    sections = [f"Task: {task}"]
    if context:
        sections.append(f"Context:\n{context}")
    if examples:
        sections.append("Examples:\n" + "\n".join(f"- {e}" for e in examples))
    if constraints:
        sections.append("Constraints:\n" + "\n".join(f"- {c}" for c in constraints))
    return "\n\n".join(sections)


def test_169_conditional_sections() -> None:
    minimal = build_prompt("Translate to French")
    assert minimal == "Task: Translate to French"
    full = build_prompt("Translate", context="Menu text", examples=["hi -> salut"], constraints=["Be formal"])
    assert full.index("Task:") < full.index("Context:") < full.index("Examples:") < full.index("Constraints:")
    # Empty lists and empty strings are treated like "not provided"
    assert build_prompt("Translate", context="", examples=[], constraints=None) == "Task: Translate"


# AI Example 170: Snapshot-style expected-text assertion
def render_summary_prompt(title: str, bullets: list[str]) -> str:
    body = "\n".join(f"* {b}" for b in bullets)
    return f"# {title}\n{body}\n\nWrite a one-sentence summary."


def test_170_snapshot_style_expected_text() -> None:
    expected = textwrap.dedent(
        """\
        # Release notes
        * Faster retrieval
        * Fixed tokenizer bug

        Write a one-sentence summary."""
    )
    # Pinning the full text catches accidental prompt edits (a silent quality risk)
    assert render_summary_prompt("Release notes", ["Faster retrieval", "Fixed tokenizer bug"]) == expected
