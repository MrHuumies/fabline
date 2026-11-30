"""Small GRU token generator for the splitter/merger layout grammar."""

from __future__ import annotations

import json
import random
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.tasks.layout_grammar import (
    LayoutSpec,
    canonical,
    generate_layout,
    validate_layout,
)
from fabline.tasks.layout_tokens import TOKENS, parse_tokens, to_tokens

LAYOUT_GRU_EXPERIMENT = "0121"

PAD = "<pad>"
BOS = "<bos>"
EOS = "X"


@dataclass(frozen=True)
class LayoutGRUConfig:
    configurations: tuple[tuple[str, int], ...] = (
        ("ingot", 14),
        ("gear", 16),
    )
    train_layouts: int = 2_000
    samples: int = 200
    seed_start: int = 20_000
    epochs: int = 12
    hidden: int = 96
    embedding: int = 32
    batch_size: int = 32
    learning_rate: float = 1e-3
    max_tokens: int = 120


def _torch() -> Any:
    import torch  # type: ignore[import-not-found,unused-ignore]

    torch.set_num_threads(1)
    return torch


def _vocab() -> dict[str, int]:
    tokens = [PAD, BOS, *TOKENS]
    return {token: index for index, token in enumerate(tokens)}


def _encode(sequence: list[str], vocab: dict[str, int]) -> list[int]:
    return [vocab[token] for token in sequence]


class GRULayoutModel:
    def __init__(self, cfg: LayoutGRUConfig) -> None:
        torch = _torch()
        self.torch = torch
        self.cfg = cfg
        self.vocab = _vocab()
        self.inverse = {index: token for token, index in self.vocab.items()}
        self.model: Any | None = None

    def fit(self, sequences: list[list[str]]) -> dict[str, Any]:
        torch = self.torch
        from torch import nn

        encoded = [
            _encode([BOS, *sequence, EOS], self.vocab)
            for sequence in sequences
        ]
        max_len = max(len(sequence) for sequence in encoded) - 1
        data = np.full((len(encoded), max_len), self.vocab[PAD], dtype=np.int64)
        for row, sequence in enumerate(encoded):
            data[row, : len(sequence) - 1] = sequence[:-1]
        targets = np.full((len(encoded), max_len), -1, dtype=np.int64)
        for row, sequence in enumerate(encoded):
            targets[row, : len(sequence) - 1] = sequence[1:]

        vocab_size = len(self.vocab)
        embedding_dim = self.cfg.embedding
        hidden_dim = self.cfg.hidden

        class Model(nn.Module):  # type: ignore[misc,unused-ignore]
            def __init__(self) -> None:
                super().__init__()
                self.embed = nn.Embedding(vocab_size, embedding_dim)
                self.gru = nn.GRU(
                    embedding_dim, hidden_dim, batch_first=True
                )
                self.head = nn.Linear(hidden_dim, vocab_size)

            def forward(self, x: Any) -> Any:
                embedded = self.embed(x)
                output, _ = self.gru(embedded)
                return self.head(output)

        model = Model()
        self.model = model
        optimizer = torch.optim.Adam(model.parameters(), lr=self.cfg.learning_rate)
        loss_fn = nn.CrossEntropyLoss(ignore_index=-1)
        order = np.arange(len(data))
        shuffle_rng = np.random.default_rng(0)
        for _ in range(self.cfg.epochs):
            shuffle_rng.shuffle(order)
            for start in range(0, len(order), self.cfg.batch_size):
                batch = order[start : start + self.cfg.batch_size]
                x = torch.as_tensor(data[batch], dtype=torch.long)
                y = torch.as_tensor(targets[batch], dtype=torch.long)
                logits = model(x)
                loss = loss_fn(logits.reshape(-1, len(self.vocab)), y.reshape(-1))
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
        return {
            "rows": int(len(data)),
            "max_len": int(max_len),
            "parameters": int(sum(p.numel() for p in model.parameters())),
        }

    def sample(self, rng: random.Random) -> list[str]:
        torch = self.torch
        if self.model is None:
            raise RuntimeError("GRU is not fitted")
        tokens = [BOS]
        hidden = None
        for _ in range(self.cfg.max_tokens):
            x = torch.as_tensor(
                [[self.vocab[tokens[-1]]]], dtype=torch.long
            )
            embedded = self.model.embed(x)
            output, hidden = self.model.gru(embedded, hidden)
            logits = self.model.head(output[:, -1, :])[0]
            probabilities = torch.softmax(logits, dim=-1).detach().numpy()
            choice = rng.random()
            cumulative = 0.0
            token = EOS
            for index, probability in enumerate(probabilities):
                cumulative += float(probability)
                if choice <= cumulative:
                    token = self.inverse[int(index)]
                    break
            if token in (EOS, PAD, BOS):
                break
            tokens.append(token)
        return tokens[1:]


def _metrics(
    specs: Sequence[LayoutSpec | None],
    *,
    target: str,
    budget: int,
    train_signatures: set[str],
) -> dict[str, Any]:
    parsed = [spec for spec in specs if spec is not None]
    valid = [spec for spec in parsed if not validate_layout(spec)]
    signatures = {canonical(spec.root) for spec in valid}
    return {
        "samples": len(specs),
        "parse_rate": len(parsed) / max(1, len(specs)),
        "validity_rate": len(valid) / max(1, len(specs)),
        "target_rate": sum(1 for spec in valid if spec.target == target)
        / max(1, len(specs)),
        "budget_rate": sum(1 for spec in valid if spec.module_count() <= budget)
        / max(1, len(specs)),
        "unique": len(signatures),
        "unique_ratio": len(signatures) / max(1, len(valid)),
        "novelty": len(signatures - train_signatures)
        / max(1, len(signatures)),
    }


def run_layout_gru(
    cfg: LayoutGRUConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or LayoutGRUConfig()
    results: dict[str, Any] = {}
    for target, budget in cfg.configurations:
        train_specs = [
            generate_layout(cfg.seed_start + offset, target, budget)
            for offset in range(cfg.train_layouts)
        ]
        train_signatures = {canonical(spec.root) for spec in train_specs}
        sequences = [to_tokens(spec.root) for spec in train_specs]
        model = GRULayoutModel(cfg)
        meta = model.fit(sequences)
        rng = random.Random(cfg.seed_start + 7_919)
        sampled: list[LayoutSpec | None] = []
        for _ in range(cfg.samples):
            tokens = model.sample(rng)
            try:
                root = parse_tokens(tokens)
            except (ValueError, IndexError):
                sampled.append(None)
                continue
            sampled.append(LayoutSpec(target, budget, root))
        random_specs = [
            generate_layout(cfg.seed_start + 50_000 + offset, target, budget)
            for offset in range(cfg.samples)
        ]
        results[f"{target}_{budget}"] = {
            "target": target,
            "budget": budget,
            "model": meta,
            "random": _metrics(
                random_specs, target=target, budget=budget,
                train_signatures=train_signatures,
            ),
            "gru": _metrics(
                sampled, target=target, budget=budget,
                train_signatures=train_signatures,
            ),
        }
    gates = {
        "H1_random_valid": all(
            row["random"]["validity_rate"] >= 0.99 for row in results.values()
        ),
        "H2_gru_parse": all(
            row["gru"]["parse_rate"] >= 0.80 for row in results.values()
        ),
        "H3_gru_validity": all(
            row["gru"]["validity_rate"] >= 0.80 for row in results.values()
        ),
        "H4_target_budget": all(
            row["gru"]["target_rate"] >= 0.80
            and row["gru"]["budget_rate"] >= 0.80
            for row in results.values()
        ),
        "H5_diversity": all(
            row["gru"]["unique_ratio"] >= 0.50 for row in results.values()
        ),
        "H6_novelty": all(
            row["gru"]["novelty"] >= 0.20 for row in results.values()
        ),
        "H7_reported": True,
    }
    return {
        "experiment": LAYOUT_GRU_EXPERIMENT,
        "task": "factory.layout.grammar.v1",
        "config": {
            "configurations": [
                {"target": target, "budget": budget}
                for target, budget in cfg.configurations
            ],
            "train_layouts": cfg.train_layouts,
            "samples": cfg.samples,
            "seed_start": cfg.seed_start,
            "epochs": cfg.epochs,
            "hidden": cfg.hidden,
        },
        "results": results,
        "gates": gates,
        "positive": all(gates.values()),
        "benchmark": "none; GRU token-generation boundary",
    }


def write_layout_gru_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "layout_gru_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# GRU token layout generation",
        "",
        f"- train layouts: {report['config']['train_layouts']}",
        f"- samples: {report['config']['samples']}",
        f"- epochs: {report['config']['epochs']}",
        "",
        "| configuration | model | parse | valid | unique ratio | novelty |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        for model_name in ("random", "gru"):
            item = row[model_name]
            lines.append(
                f"| {name} | {model_name} | {item['parse_rate']:.3f} | "
                f"{item['validity_rate']:.3f} | {item['unique_ratio']:.3f} | "
                f"{item['novelty']:.3f} |"
            )
    lines.extend(["", "## Gates", "", "| Gate | Result |", "|---|---|"])
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "layout_gru_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
