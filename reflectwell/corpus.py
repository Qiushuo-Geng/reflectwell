"""Load the bundled labelled corpus and split it deterministically.

The split is index-based (every 5th record goes to evaluation), so tests
and demos always see the same train/eval partition without any random
seed.
"""

import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CORPUS_PATH = DATA_DIR / "corpus.jsonl"
RESOURCES_PATH = DATA_DIR / "resources.json"

EVAL_EVERY = 5  # one out of every five records is held out for evaluation


def load_corpus(path: Path | str = CORPUS_PATH) -> list[dict]:
    records: list[dict] = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    if not records:
        raise ValueError("Corpus file is empty")
    return records


def split_train_eval(records: list[dict]) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    train: list[tuple[str, str]] = []
    eval_set: list[tuple[str, str]] = []
    for index, record in enumerate(records):
        pair = (record["text"], record["label"])
        if index % EVAL_EVERY == EVAL_EVERY - 1:
            eval_set.append(pair)
        else:
            train.append(pair)
    return train, eval_set
