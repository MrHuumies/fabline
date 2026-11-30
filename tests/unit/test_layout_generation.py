from __future__ import annotations

from fabline.harness.layout_generation import (
    LAYOUT_GENERATION_EXPERIMENT,
    LayoutGenerationConfig,
    NgramLayoutModel,
    run_layout_generation_audit,
)
from fabline.tasks.layout_grammar import canonical, generate_layout
from fabline.tasks.layout_tokens import parse_tokens, to_tokens


def test_layout_tokens_roundtrip() -> None:
    for seed in range(5):
        spec = generate_layout(seed, "gear", 16)
        tokens = to_tokens(spec.root)
        parsed = parse_tokens(tokens)
        assert canonical(parsed) == canonical(spec.root)


def test_ngram_layout_model_samples() -> None:
    sequences = [
        to_tokens(generate_layout(seed, "ingot", 14).root)
        for seed in range(20)
    ]
    model = NgramLayoutModel(order=2)
    model.fit(sequences)
    import random

    tokens = model.sample(random.Random(0), max_tokens=20)
    assert tokens


def test_layout_generation_audit_smoke() -> None:
    report = run_layout_generation_audit(
        LayoutGenerationConfig(
            configurations=(("ingot", 14),),
            train_layouts=20,
            samples=5,
            seed_start=20_000,
            order=3,
        )
    )
    assert report["experiment"] == LAYOUT_GENERATION_EXPERIMENT
    assert report["gates"]["H1_random_grammar"] is True
    assert report["results"]["ingot_14"]["random_grammar"]["validity_rate"] == 1.0
