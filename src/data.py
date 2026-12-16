import random
from typing import List, Tuple, Dict
import torch
from torch.utils.data import Dataset, Sampler

# BIO tag scheme for CoNLL-style NER
TAG_TO_ID: Dict[str, int] = {
    "O": 0,
    "B-PER": 1,
    "I-PER": 2,
    "B-ORG": 3,
    "I-ORG": 4,
    "B-LOC": 5,
    "I-LOC": 6,
    "B-MISC": 7,
    "I-MISC": 8,
}
ID_TO_TAG: Dict[int, str] = {v: k for k, v in TAG_TO_ID.items()}

PAD_TOKEN = "<PAD>"
UNK_TOKEN = "<UNK>"

_PERSONS = [
    ["Alice", "Johnson"], ["Bob", "Smith"], ["Dr.", "Elena", "Rostova"],
    ["Marcus", "Vance"], ["Priya", "Nair"], ["John", "Doe"],
    ["Prof.", "Alan", "Turing"], ["Marie", "Curie"], ["David", "Kim"],
]
_ORGS = [
    ["Google"], ["Microsoft", "Corp"], ["OpenAI"], ["Stanford", "University"],
    ["United", "Nations"], ["NASA"], ["NVIDIA", "Corporation"], ["MIT"],
]
_LOCS = [
    ["New", "York"], ["London"], ["San", "Francisco"], ["Tokyo"],
    ["Berlin"], ["Paris"], ["Bangalore"], ["Silicon", "Valley"],
]
_MISCS = [
    ["Python"], ["CUDA"], ["Transformer"], ["PyTorch"],
    ["European", "Union"], ["World", "Cup"], ["AI", "Summit"],
]
_FILLERS = [
    "announced", "visited", "developed", "launched", "studied", "met",
    "collaborated", "presented", "research", "at", "in", "near", "with",
    "yesterday", "today", "during", "the", "annual", "conference", "on",
    "and", "discussed", "new", "methods", "for", "fast", "processing",
]


def generate_ner_corpus(num_samples: int = 2000, seed: int = 42) -> List[Tuple[List[str], List[str]]]:
    """Generate a synthetic CoNLL-style NER dataset with variable-length sentences."""
    rng = random.Random(seed)
    corpus: List[Tuple[List[str], List[str]]] = []

    for _ in range(num_samples):
        tokens: List[str] = []
        tags: List[str] = []

        # Vary sentence length between 6 and 64 tokens to test padding & smart batching
        num_clauses = rng.randint(1, 5)
        for c in range(num_clauses):
            if c > 0:
                tokens.append(rng.choice(["and", "while", "before", "after"]))
                tags.append("O")

            per = rng.choice(_PERSONS)
            org = rng.choice(_ORGS)
            loc = rng.choice(_LOCS)
            misc = rng.choice(_MISCS)

            # Person
            for i, w in enumerate(per):
                tokens.append(w)
                tags.append("B-PER" if i == 0 else "I-PER")

            # Action
            for w in rng.sample(_FILLERS, rng.randint(2, 4)):
                tokens.append(w)
                tags.append("O")

            # Org
            for i, w in enumerate(org):
                tokens.append(w)
                tags.append("B-ORG" if i == 0 else "I-ORG")

            tokens.append("in")
            tags.append("O")

            # Location
            for i, w in enumerate(loc):
                tokens.append(w)
                tags.append("B-LOC" if i == 0 else "I-LOC")

            if rng.random() < 0.6:
                tokens.append("using")
                tags.append("O")
                for i, w in enumerate(misc):
                    tokens.append(w)
                    tags.append("B-MISC" if i == 0 else "I-MISC")

        corpus.append((tokens, tags))
    return corpus


def build_vocab(corpus: List[Tuple[List[str], List[str]]]) -> Dict[str, int]:
    vocab = {PAD_TOKEN: 0, UNK_TOKEN: 1}
    for tokens, _ in corpus:
        for tok in tokens:
            if tok not in vocab:
                vocab[tok] = len(vocab)
    return vocab


class NERDataset(Dataset):
    def __init__(self, corpus: List[Tuple[List[str], List[str]]], vocab: Dict[str, int]):
        self.samples: List[Tuple[List[int], List[int]]] = []
        for tokens, tags in corpus:
            input_ids = [vocab.get(t, vocab[UNK_TOKEN]) for t in tokens]
            label_ids = [TAG_TO_ID[tag] for tag in tags]
            self.samples.append((input_ids, label_ids))

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int) -> Tuple[List[int], List[int]]:
        return self.samples[idx]


class SmartBatchSampler(Sampler[List[int]]):
    """
    Length-sorted bucketed batch sampler.
    Minimizes padding waste on GPU by grouping sequences of similar lengths.
    """

    def __init__(self, dataset: NERDataset, batch_size: int, shuffle: bool = True, seed: int = 42):
        self.lengths = [len(x[0]) for x in dataset.samples]
        self.batch_size = batch_size
        self.shuffle = shuffle
        self.seed = seed
        self.epoch = 0

    def __iter__(self):
        rng = random.Random(self.seed + self.epoch)
        self.epoch += 1

        # Sort indices by sequence length
        indices = sorted(range(len(self.lengths)), key=lambda i: self.lengths[i])
        batches = [
            indices[i : i + self.batch_size]
            for i in range(0, len(indices), self.batch_size)
        ]
        if self.shuffle:
            rng.shuffle(batches)
        for b in batches:
            yield b

    def __len__(self) -> int:
        return (len(self.lengths) + self.batch_size - 1) // self.batch_size


def collate_ner_batch(
    batch: List[Tuple[List[int], List[int]]],
    pad_id: int = 0,
    ignore_index: int = -100,
) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    """Pad batch dynamically to the longest sequence in the batch."""
    max_len = max(len(x[0]) for x in batch)
    bsz = len(batch)

    input_ids = torch.full((bsz, max_len), pad_id, dtype=torch.long)
    labels = torch.full((bsz, max_len), ignore_index, dtype=torch.long)
    attention_mask = torch.zeros((bsz, max_len), dtype=torch.bool)

    for i, (ids, lbls) in enumerate(batch):
        seq_len = len(ids)
        input_ids[i, :seq_len] = torch.tensor(ids, dtype=torch.long)
        labels[i, :seq_len] = torch.tensor(lbls, dtype=torch.long)
        attention_mask[i, :seq_len] = True

    return input_ids, labels, attention_mask
