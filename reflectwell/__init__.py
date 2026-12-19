"""ReflectWell — an offline AI community-resource navigator.

ReflectWell turns a short first-person statement (e.g. "I can't afford
groceries and feel anxious") into a matched set of community support
categories, using a from-scratch TF-IDF + Multinomial Naive Bayes text
classifier trained on a bundled labelled corpus. The engine also runs
multi-turn clarification dialogues: low-confidence or ambiguous statements
are sent to a clarification question instead of a hard guess, and empty
input is refused. The package runs fully offline with the Python standard
library; no API keys or downloads are required.

ReflectWell is a screening and referral support tool, not medical,
legal, or financial advice.
"""

__version__ = "1.1.0"

from .engine import ReflectWellEngine  # noqa: F401
