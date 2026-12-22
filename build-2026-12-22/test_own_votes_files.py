"""PYTHONPATH=<v2>/backend python -m pytest build-2026-12-22/test_own_votes_files.py"""

import pytest
from own_votes_files import published_reason, shortened

HOUSE = "ACME"
QUOTE = """For - We will vote on this resolution on a case-by-case basis:
- Approve Provision of Guarantee
OUR GUIDELINES
8. Related-Party Transactions
8.1.1. The parties on both sides of the transaction.
Generally AGAINST, if one of the following applies:
8.1.10. Something is not disclosed."""


@pytest.mark.parametrize(
    ("published", "expected"),
    [
        (None, ""),
        ("NA<br>NA", ""),
        ("Against - 1.1.9. Too many mandates.<br>Against - 1.1.9. Too many mandates.", "Against - 1.1.9. Too many mandates."),
        ("Against - 1.1.9. Too many mandates.<br>NA<br>1.1.25. No attendance.", "Against - 1.1.9. Too many mandates.\n1.1.25. No attendance."),
        ("For - ACME considers this on a case-by-case basis.", "For - We consider this on a case-by-case basis."),
        ("The seat is not in line with the ACME policy. ACME will vote against.", "The seat is not in line with our policy. We will vote against."),
        ("Not addressed by ACME, nor under ACME guidelines.", "Not addressed by us, nor under our guidelines."),
    ],
)
def test_reason_is_the_published_text_without_the_name(published, expected):
    assert published_reason(published, HOUSE) == expected


def test_a_quoted_guideline_is_left_out_and_its_section_stays():
    assert shortened(QUOTE) == (
        "For - We will vote on this resolution on a case-by-case basis:\n- Approve Provision of Guarantee\n"
        "8.1. [Shortened: the quoted guideline is left out]"
    )
    assert shortened("For - Case by case:\n OUR GUIDELINES\n7.2. Mergers\n7.2.4. A rule.").endswith("\n7.2. [Shortened: the quoted guideline is left out]")
    assert shortened(QUOTE.replace("OUR GUIDELINES\n8. Related-Party Transactions", "In evaluating resolutions that name a subject, we consider:")) == shortened(QUOTE)
    assert shortened("- The subject is not addressed under our guidelines.") == "- The subject is not addressed under our guidelines."


@pytest.mark.parametrize("sentence", ["- The company is on the Watchlist A", "- The company is on our  watchlist (B)."])
def test_the_watchlist_sentence_is_left_out(sentence):
    assert shortened(f"Against - 2.2.1. A reason.\n\n{sentence}\n\n1.1.25. Another.") == (
        "Against - 2.2.1. A reason.\n\n- [Shortened: one sentence is left out]\n\n1.1.25. Another."
    )
