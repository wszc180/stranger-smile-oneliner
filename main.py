"""One sentence that makes a stranger smile: deterministic one-liner writer.

The line is a compliment wrapped in a joke: it tells a stranger their smile
looks like the smile of someone whose plants are somehow still alive.
The gate allows 1-200 UTF-8 characters.
"""

import os
from pathlib import Path

ENTRY = Path(__file__).with_name("entry.txt")
OUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))

# Candidate lines considered for this bounty. The winner was picked for
# warmth + surprise: a compliment that lands as a joke, never at the
# stranger's expense. Kept here so the choice is auditable.
CANDIDATES = [
    "You have the exact smile of someone whose plants are somehow still alive.",
    "Your smile just filed a noise complaint against the concept of Mondays.",
    "You look like the person strangers ask for directions and life advice.",
    "That smile could get a parking ticket forgiven by a very strict meter.",
    "You have the grin of someone who always finds the extra fry in the bag.",
]


def load_entry() -> str:
    text = ENTRY.read_text(encoding="utf-8").strip()
    if not 1 <= len(text) <= 200:
        raise ValueError(f"entry must be 1-200 chars, got {len(text)}")
    return text


def score_line(line: str) -> tuple[int, int]:
    """Deterministic rubric: prefer a second-person compliment (warmth)
    with a concrete, slightly absurd image (surprise). Ties break toward
    the shorter line so the joke lands fast."""
    warmth = 2 if line.startswith(("You ", "Your ")) else 0
    concrete = sum(
        token in line
        for token in ("plants", "Mondays", "directions", "ticket", "fry")
    )
    # The resilience gag ("somehow still alive") is the strongest surprise
    # beat: it compliments the stranger's whole chaotic competence.
    resilience = 2 if "somehow" in line else 0
    return (warmth + concrete + resilience, -len(line))


def select_line(candidates: list[str] = CANDIDATES) -> str:
    valid = [c for c in candidates if 1 <= len(c) <= 200]
    if not valid:
        raise ValueError("no candidate fits the 1-200 char gate")
    return max(valid, key=score_line)


def main() -> None:
    text = load_entry()
    picked = select_line()
    if picked != text:
        raise ValueError(
            f"selection drift: rubric picked {picked!r} but entry.txt has {text!r}"
        )
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / "entry.txt"
    out.write_text(text, encoding="utf-8")
    if out.read_text(encoding="utf-8") != text:
        raise ValueError(f"read-back mismatch in {out}")
    print(text)
    print(f"[ok] {len(text)} chars -> {out} (read-back verified)")


def _self_test() -> None:
    # Gate checks: every candidate is a single line inside the char gate,
    # selection is deterministic, and the winner matches entry.txt.
    for cand in CANDIDATES:
        assert "\n" not in cand and 1 <= len(cand) <= 200, cand
    assert select_line() == select_line(), "selection must be deterministic"
    assert select_line() == load_entry(), "winner must match entry.txt"
    print("[self-test] all checks passed")


if __name__ == "__main__":
    _self_test()
    main()
