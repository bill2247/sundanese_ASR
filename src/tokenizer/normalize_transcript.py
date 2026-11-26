from __future__ import annotations

import re
import unicodedata
from dataclasses import asdict, dataclass, field
from typing import Any


NON_SPEECH_TAGS = ("noise", "unclear", "overlap", "s")
FILLER_WORDS = ("e", "ee", "eee", "em", "emm", "hm", "hmm", "mm", "uh", "um")
TAG_POLICIES = ("unwrap", "remove", "keep")
HYPHEN_POLICIES = ("space", "remove", "keep")
APOSTROPHE_POLICIES = ("remove", "keep")
SUNDANESE_ACCENTED = "éê"

_TAG_RE = re.compile(r"\[([^\[\]]*)\]")
_HYPHENS = "-‐‑"  # hyphen-minus, hyphen, non-breaking hyphen
# Always applied: unify look-alike characters.
_CHAR_MAP = {"‘": "'", "’": "'", "ʼ": "'", "`": "'", " ": " "}
# Applied with remove_punctuation: separators that sit between words.
_SEPARATORS = {"…": " ", "–": " ", "—": " "}  # ellipsis, en dash, em dash


@dataclass(frozen=True)
class TranscriptNormalizationConfig:
    unicode_form: str = "NFC"
    tag_policy: str = "unwrap"  # unwrap: drop non-speech tags, keep spoken content
    non_speech_tags: tuple[str, ...] = NON_SPEECH_TAGS
    lowercase: bool = True
    remove_punctuation: bool = True
    hyphen: str = "space"
    apostrophe: str = "remove"
    fold_accents: bool = False  # é -> e, ê -> e
    fold_e_circumflex: bool = False  # ê -> e only
    remove_fillers: bool = False
    filler_words: tuple[str, ...] = FILLER_WORDS

    def __post_init__(self) -> None:
        for name, value, allowed in (
            ("tag_policy", self.tag_policy, TAG_POLICIES),
            ("hyphen", self.hyphen, HYPHEN_POLICIES),
            ("apostrophe", self.apostrophe, APOSTROPHE_POLICIES),
        ):
            if value not in allowed:
                raise ValueError(f"{name}={value!r}, expected one of {allowed}")
        if self.unicode_form not in ("NFC", "NFKC"):
            raise ValueError("unicode_form must be NFC or NFKC")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def kept_accented_characters(self) -> str:
        # é = taling /ɛ/; ê = pepet /ə/ in orthographies that mark it (plain "e" otherwise)
        if self.fold_accents:
            return ""
        if self.fold_e_circumflex:
            return SUNDANESE_ACCENTED.replace("ê", "")
        return SUNDANESE_ACCENTED

    def expected_characters(self) -> set[str]:
        chars = set("abcdefghijklmnopqrstuvwxyz ")
        accented = self.kept_accented_characters()
        chars |= set(accented)
        if not self.lowercase:
            chars |= set("ABCDEFGHIJKLMNOPQRSTUVWXYZ") | set(accented.upper())
        if self.hyphen == "keep":
            chars.add("-")
        if self.apostrophe == "keep":
            chars.add("'")
        return chars


# Named configurations. "default" builds training targets; the rest are E5
# variants applied to the same predictions/references.
PRESETS: dict[str, TranscriptNormalizationConfig] = {
    "minimal": TranscriptNormalizationConfig(
        tag_policy="keep", lowercase=False, remove_punctuation=False, hyphen="keep", apostrophe="keep"
    ),
    "default": TranscriptNormalizationConfig(fold_e_circumflex=True),
    "no_fillers": TranscriptNormalizationConfig(fold_e_circumflex=True, remove_fillers=True),
    "fold_e_circumflex": TranscriptNormalizationConfig(fold_e_circumflex=True),
    "fold_accents": TranscriptNormalizationConfig(fold_accents=True),
    "aggressive": TranscriptNormalizationConfig(remove_fillers=True, fold_accents=True),
}


@dataclass
class NormalizedTranscript:
    text: str
    warnings: list[str] = field(default_factory=list)


def _clean_tag_content(content: str) -> str:
    return " ".join("".join(ch if ch.isalnum() else " " for ch in content.lower()).split())


def _replace_tags(text: str, config: TranscriptNormalizationConfig) -> str:
    if config.tag_policy == "keep":
        return text
    non_speech = {tag.lower() for tag in config.non_speech_tags}

    def substitute(match: re.Match[str]) -> str:
        if config.tag_policy == "remove":
            return " "
        content = _clean_tag_content(match.group(1))
        return " " if content in non_speech else f" {content} "

    return _TAG_RE.sub(substitute, text)


def _strip_punctuation(text: str, config: TranscriptNormalizationConfig) -> str:
    out = []
    for ch in text:
        if ch in _HYPHENS:
            out.append({"space": " ", "remove": "", "keep": "-"}[config.hyphen])
        elif ch == "'":
            out.append("" if config.apostrophe == "remove" else "'")
        elif unicodedata.category(ch)[0] in ("P", "S"):
            out.append(" ")
        else:
            out.append(ch)
    return "".join(out)


def _fold_accents(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text)
    return unicodedata.normalize("NFC", "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn"))


def normalize_transcript_detailed(
    text: str, config: TranscriptNormalizationConfig = TranscriptNormalizationConfig()
) -> NormalizedTranscript:
    """Normalize ``text`` and report anything the caller should act on."""
    out = unicodedata.normalize(config.unicode_form, text or "")
    out = "".join(_CHAR_MAP.get(ch, ch) for ch in out)
    out = _replace_tags(out, config)
    if config.lowercase:
        out = out.lower()
    if config.remove_punctuation:
        out = "".join(_SEPARATORS.get(ch, ch) for ch in out)
        out = _strip_punctuation(out, config)
    if config.fold_e_circumflex:
        out = out.replace("ê", "e").replace("Ê", "E")
    if config.fold_accents:
        out = _fold_accents(out)
    tokens = out.split()
    if config.remove_fillers:
        fillers = {word.lower() for word in config.filler_words}
        tokens = [token for token in tokens if token.lower() not in fillers]
    out = " ".join(tokens)

    warnings = []
    if not out:
        warnings.append("empty_transcript")
    if any(ch.isdigit() for ch in out):
        warnings.append("contains_digits")
    if config.remove_punctuation:
        expected = config.expected_characters()
        if any(ch not in expected and not ch.isdigit() for ch in out):
            warnings.append("unexpected_characters")
    return NormalizedTranscript(out, warnings)


def normalize_transcript(text: str, config: TranscriptNormalizationConfig | str = "default") -> str:
    if isinstance(config, str):
        config = get_preset(config)
    return normalize_transcript_detailed(text, config).text


def get_preset(name: str) -> TranscriptNormalizationConfig:
    try:
        return PRESETS[name]
    except KeyError:
        raise ValueError(f"unknown normalization preset {name!r}; available: {', '.join(PRESETS)}") from None


def unexpected_characters(text: str, config: TranscriptNormalizationConfig) -> list[str]:
    expected = config.expected_characters()
    return sorted({ch for ch in text if ch not in expected and not ch.isdigit()})


__all__ = [
    "PRESETS",
    "NormalizedTranscript",
    "TranscriptNormalizationConfig",
    "get_preset",
    "normalize_transcript",
    "normalize_transcript_detailed",
    "unexpected_characters",
]
