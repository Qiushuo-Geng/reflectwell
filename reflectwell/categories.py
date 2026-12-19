"""Category metadata, display labels, descriptions, and clarification synonyms."""

CATEGORY_META: dict[str, dict[str, object]] = {
    "food_aid": {
        "label": "Food & groceries",
        "description": "Food banks, free meals, groceries, pantry and baby formula support.",
        "synonyms": [
            "food", "groceries", "grocery", "meal", "meals", "pantry", "kitchen",
            "soup", "hungry", "fridge", "rice", "beans", "milk", "bread",
            "produce", "formula", "eat", "grocery",
        ],
    },
    "mental_health": {
        "label": "Mental health & counseling",
        "description": "Counseling, therapy, crisis lines, peer and emotional support.",
        "synonyms": [
            "anxiety", "anxious", "panic", "counseling", "therapy", "therapist",
            "counselor", "grief", "depression", "depressed", "mood", "lonely",
            "isolated", "stress", "burnout", "burnt", "self-harm", "crisis",
            "emotional", "wellbeing", "well-being", "sleep", "insomnia",
        ],
    },
    "housing_relief": {
        "label": "Housing & shelter",
        "description": "Shelter beds, motel vouchers, rent and eviction relief, transitional housing.",
        "synonyms": [
            "eviction", "evicted", "rent", "shelter", "housing", "homeless",
            "homelessness", "lease", "motel", "voucher", "transitional",
            "foreclosure", "couch", "address", "accommodation", "staying", "street",
        ],
    },
    "elder_care": {
        "label": "Elder & senior care",
        "description": "In-home senior care, respite, caregiver support, mobility and meal help.",
        "synonyms": [
            "elder", "elderly", "senior", "grandmother", "grandfather", "mom",
            "dad", "mother", "father", "aging", "dementia", "frail", "mobility",
            "respite", "caregiver", "falls", "visitor", "medication", "welfare",
        ],
    },
    "childcare": {
        "label": "Childcare & early learning",
        "description": "Daycare, after-school care, nursery, playgroups and childcare subsidies.",
        "synonyms": [
            "childcare", "daycare", "babysitting", "babysitter", "nursery",
            "preschool", "playgroup", "after-school", "kids", "children",
            "toddler", "infant", "infants", "homework", "child", "nanny",
        ],
    },
    "utility_relief": {
        "label": "Utility & bill relief",
        "description": "Help with electricity, gas, water, internet, phone bills and deposits.",
        "synonyms": [
            "electricity", "electric", "power", "heating", "heat", "gas",
            "water", "internet", "phone", "bill", "bills", "utility",
            "utilities", "shut-off", "meter", "deposit", "energy", "cooling",
            "prepaid", "top-up", "unpaid", "overdue",
        ],
    },
}

CATEGORY_ORDER = list(CATEGORY_META)


def match_category_by_answer(answer: str, candidates: list[str]) -> str | None:
    """Match a free-text answer to one of the candidate categories by synonym overlap.

    Returns the candidate key with the most synonym hits, or None if no match.
    """
    tokens = set((answer or "").lower().split())
    best_key: str | None = None
    best_score = 0
    for key in candidates:
        synonyms = CATEGORY_META[key]["synonyms"]  # type: ignore[index]
        score = sum(1 for syn in synonyms if syn in tokens or any(syn in t for t in tokens))
        if score > best_score:
            best_key, best_score = key, score
    return best_key if best_score > 0 else None
