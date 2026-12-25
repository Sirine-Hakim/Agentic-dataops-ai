import pytest

from tools.data_quality_tools import (
    detect_missing_payments,
    detect_payment_mismatches
)


def test_clean_data_quality():

    missing = detect_missing_payments("CLEAN")
    mismatches = detect_payment_mismatches("CLEAN")

    assert missing["missing_count"] == 0
    assert mismatches["mismatch_count"] == 0


def test_detect_missing_payments():

    result = detect_missing_payments(
        "INC001",
        max_examples=5
    )

    assert result["missing_count"] == 30
    assert result["missing_rate_percent"] == 0.3
    assert len(result["sample_orders"]) == 5


def test_detect_payment_mismatches():

    result = detect_payment_mismatches("INC001")

    assert result["mismatch_count"] == 0


def test_reject_unknown_dataset():

    with pytest.raises(ValueError):
        detect_missing_payments("UNKNOWN")
        