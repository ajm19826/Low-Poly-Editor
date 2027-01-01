import json
import math
import re
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
TRAINING_ROOT = ROOT / 'training'
DATASET_ROOT = TRAINING_ROOT / 'datasets'
CHECKPOINT_ROOT = TRAINING_ROOT / 'checkpoints'


def inspect_training() -> dict:
    datasets = sorted(DATASET_ROOT.glob('*.json')) if DATASET_ROOT.exists() else []
    checkpoints = sorted(CHECKPOINT_ROOT.glob('*.json')) if CHECKPOINT_ROOT.exists() else []
    valid_examples = 0
    invalid_examples = []
    for dataset in datasets:
        try:
            payload = json.loads(dataset.read_text(encoding='utf-8'))
            examples = payload if isinstance(payload, list) else payload.get('examples', [])
            for index, example in enumerate(examples):
                if isinstance(example, dict) and example.get('topic') and example.get('narration'):
                    valid_examples += 1
                else:
                    invalid_examples.append(f'{dataset.name}:{index}')
        except Exception as error:
            invalid_examples.append(f'{dataset.name}:{error}')
    return {
        'training_root': str(TRAINING_ROOT),
        'datasets': [str(path) for path in datasets],
        'checkpoints': [str(path) for path in checkpoints],
        'valid_examples': valid_examples,
        'invalid_examples': invalid_examples,
        'status': 'validated' if not invalid_examples and valid_examples else 'needs_dataset',
    }


def train_checkpoint() -> dict:
    inspection = inspect_training()
    if inspection['status'] != 'validated':
        raise RuntimeError('No valid training dataset is available')

    bigrams = Counter()
    openings = Counter()
    endings = Counter()
    total_examples = 0
    for dataset in [Path(item) for item in inspection['datasets']]:
        payload = json.loads(dataset.read_text(encoding='utf-8'))
        examples = payload if isinstance(payload, list) else payload.get('examples', [])
        for example in examples:
            words = re.findall(r"[a-z0-9]+", str(example['narration']).lower())
            if len(words) >= 4:
                openings.update([tuple(words[:3])])
                endings.update([tuple(words[-3:])])
                bigrams.update(zip(words, words[1:]))
                total_examples += 1

    CHECKPOINT_ROOT.mkdir(parents=True, exist_ok=True)
    checkpoint = CHECKPOINT_ROOT / 'lowpoly_script_ngram_v1.json'
    payload = {
        'format': 'lowpoly-ngram-checkpoint',
        'version': 1,
        'training_examples': total_examples,
        'training_method': 'count-based-local-bigram-and-boundary-model',
        'openings': [[list(key), value] for key, value in openings.most_common(100)],
        'endings': [[list(key), value] for key, value in endings.most_common(100)],
        'bigrams': [[list(key), value] for key, value in bigrams.most_common(500)],
    }
    checkpoint.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
    return inspect_training() | {'trained_checkpoint': str(checkpoint), 'training_examples': total_examples}
