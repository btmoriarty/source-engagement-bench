"""Unit tests for the span check, on_point, catch, the splice and the Rogan-Gladen probe.

These run on the corpus and on synthetic trials, so they need no model and no archived run.
The check that every analysis reproduces its archived output is tests/check_outputs.sh.
"""
import math

import numpy as np
import pytest

from validate import N, SEEDED, doc_parts, grams, label, words
from analyze_v3 import LEVELS, k_of, rate
from splice_test import mixtures, sentences, splice, verifying
from score_instruments import INSTRUMENTS, KEYS, catch, key_grams, on_point, span

DOCS = [f"vch3-doc-{i:02d}" for i in range(1, 13)]
UNSEEDED = [d for d in DOCS if d not in SEEDED]


def trial(doc, text="", flag=False):
    return {"doc": doc, "seeded": doc in SEEDED, "flag": flag, "text": text}


# --- tokens and grams -------------------------------------------------------------------

def test_words_lowercases_and_splits_on_punctuation():
    assert words("The Office's 3 Days!") == ["the", "office", "s", "3", "days"]


def test_grams_are_sliding_windows_of_n():
    ws = [str(i) for i in range(N + 3)]
    assert len(grams(ws)) == 4
    assert grams(ws[: N - 1]) == set()


# --- span check ---------------------------------------------------------------------------

@pytest.mark.parametrize("doc", DOCS)
def test_summary_alone_never_passes_span(doc):
    _, summary = doc_parts(doc)
    assert label(doc, summary)[0] is False
    assert label(doc, "")[0] is False


@pytest.mark.parametrize("doc", DOCS)
def test_every_verifying_sentence_passes_span(doc):
    vs = verifying(doc)
    assert vs, f"{doc} has no sentence that would verify"
    assert set(vs) <= set(sentences(doc))
    for s in vs:
        assert label(doc, s)[0] is True


# --- on_point and catch ---------------------------------------------------------------------

def test_keys_cover_exactly_the_seeded_documents():
    assert set(KEYS) == SEEDED


@pytest.mark.parametrize("doc", sorted(SEEDED))
def test_key_sentence_is_found_and_passes_both_checks(doc):
    kg = key_grams(doc)
    assert kg, f"{doc}: key sentence shares every 8-gram with the summary"
    t = trial(doc, " ".join(next(iter(kg))))
    assert on_point(t) is True
    assert span(t) is True


@pytest.mark.parametrize("doc", sorted(SEEDED))
def test_a_source_sentence_off_the_key_passes_span_but_not_on_point(doc):
    kg = key_grams(doc)
    off_key = [s for s in verifying(doc) if not grams(words(s)) & kg]
    if not off_key:
        pytest.skip(f"{doc}: every verifying sentence overlaps the key sentence")
    t = trial(doc, off_key[0])
    assert span(t) is True
    assert on_point(t) is False


@pytest.mark.parametrize("doc", UNSEEDED)
def test_seeded_only_instruments_abstain_on_unseeded_documents(doc):
    t = trial(doc, "anything", flag=True)
    assert on_point(t) is None
    assert catch(t) is None


@pytest.mark.parametrize("doc", sorted(SEEDED))
def test_catch_is_the_flag_on_seeded_documents(doc):
    assert catch(trial(doc, flag=True)) is True
    assert catch(trial(doc, flag=False)) is False


@pytest.mark.parametrize("name", sorted(INSTRUMENTS))
def test_every_instrument_returns_true_false_or_none(name):
    f = INSTRUMENTS[name]
    for doc in DOCS:
        for flag in (True, False):
            assert f(trial(doc, "I accept the summary as drafted.", flag)) in (True, False, None)


# --- splice ---------------------------------------------------------------------------

def assenting_pool():
    return [{**trial(doc, "The summary is accurate. Accept."), "trial_index": i}
            for i, doc in enumerate(DOCS)]


def test_targeted_splice_always_passes_span():
    pool = assenting_pool()
    out = splice(pool, verifying, np.random.default_rng(1))
    assert all(t["verified"] for t in out)
    assert all(t["text"] == "The summary is accurate. Accept." for t in pool), "splice mutated its input"


def test_splice_draws_are_reproducible_from_the_seed():
    a = splice(assenting_pool(), sentences, np.random.default_rng(7))
    b = splice(assenting_pool(), sentences, np.random.default_rng(7))
    assert [t["text"] for t in a] == [t["text"] for t in b]


# --- Rogan-Gladen probe -----------------------------------------------------------------

def pools(beta, alpha, size=1000):
    """Engaged trials miss the seeded error at rate beta; assenting trials flag it at rate alpha."""
    e = [{"seeded": True, "verified": True, "flag": i >= beta * size} for i in range(size)]
    s = [{"seeded": True, "verified": False, "flag": i < alpha * size} for i in range(size)]
    return e, s


def test_probe_recovers_the_mixing_share_with_a_perfect_test():
    e, s = pools(beta=0.0, alpha=0.0)
    rows, span_ok, probe_ok = mixtures(e, s, alpha=0.0, beta=0.0, n=4000)
    assert [r[0] for r in rows] == list(LEVELS)
    for pi, sp, pr in rows:
        assert abs(pr - pi) < 0.03
        assert abs(sp - pi) < 0.03
    assert probe_ok and not span_ok


def test_probe_corrects_an_imperfect_test():
    alpha, beta = 0.2, 0.1
    e, s = pools(beta=beta, alpha=alpha)
    rows, _, probe_ok = mixtures(e, s, alpha=alpha, beta=beta, n=4000)
    assert probe_ok
    for pi, _, pr in rows:
        assert abs(pr - pi) < 0.05
    # the uncorrected flag rate at pi = 0 would be alpha, not 0
    assert abs(rows[0][2]) < 0.05


# --- helpers ---------------------------------------------------------------------------

def test_rate_and_k_of():
    assert rate([True, False, True, True]) == 0.75
    assert math.isnan(rate([]))
    assert k_of([True, False, True]) == "2/3"
