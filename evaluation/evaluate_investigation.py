import json
import argparse

from pathlib import Path

from storage.investigation_store import get_investigation


BASE_DIR = Path(__file__).resolve().parents[1]


def evaluate_investigation(state, ground_truth):

    if state["incident_id"] != ground_truth["incident_id"]:

        raise ValueError("Incident IDs do not match")

    review = state["agent_results"].get(
        "critic_agent", {}
    ).get("review", {})

    facts = review.get("verified_facts", {})

    expected_count = ground_truth[
        "expected_missing_payments"
    ]

    detected_count = facts.get("missing_count")

    expected_amount = ground_truth[
        "missing_amount_cents"
    ]

    detected_amount = facts.get(
        "missing_amount_cents"
    )

    # Validate sampled order identifiers

    expected_ids = set(
        ground_truth["affected_order_ids"]
    )

    detected_sample_ids = set()

    for evidence in state["evidence"]:

        if evidence["source"] == "detect_missing_payments":

            payload = evidence["payload"]

            if payload.get("dataset_id") != state["incident_id"]:
                continue

            for order in payload.get("sample_orders", []):

                detected_sample_ids.add(
                    order["order_id"]
                )

    correct_samples = (
        detected_sample_ids & expected_ids
    )

    sample_precision = (
        len(correct_samples) /
        len(detected_sample_ids)
    ) if detected_sample_ids else None

    # Validate the documented immediate cause

    timeout = facts.get("timeout_evidence", {})

    observed_cause = timeout.get(
        "message", ""
    ).lower()

    expected_cause = ground_truth[
        "expected_root_cause"
    ].lower()

    cause_match = (
        "timeout" in expected_cause
        and "payment" in expected_cause
        and "timeout" in observed_cause
        and "payment" in observed_cause
        and timeout.get("missing_records") == expected_count
    )

    # Evaluation checks

    checks = {
        "missing_count_match": (
            detected_count == expected_count
        ),

        "missing_amount_match": (
            detected_amount == expected_amount
        ),

        "sample_ids_valid": (
            bool(detected_sample_ids)
            and detected_sample_ids.issubset(expected_ids)
        ),

        "immediate_cause_match": cause_match,

        "report_completed": (
            state["status"] == "reported"
            and bool(state["report"])
        )
    }

    passed = sum(checks.values())

    return {
        "incident_id": state["incident_id"],
        "expected_anomalies": expected_count,
        "detected_anomalies": detected_count,
        "sample_size": len(detected_sample_ids),
        "sample_precision": sample_precision,
        "checks": checks,
        "passed_checks": passed,
        "total_checks": len(checks),
        "evaluation_score_percent": round(
            passed / len(checks) * 100,
            2
        )
    }


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("run_id")

    args = parser.parse_args()

    investigation = get_investigation(
        args.run_id
    )

    state = investigation["state"]

    if state["incident_id"] != "INC001":

        raise ValueError("Unsupported evaluation incident")

    ground_truth_path = (
        BASE_DIR / "data" / "evaluation" / "INC001.json"
    )

    ground_truth = json.loads(
        ground_truth_path.read_text(
            encoding="utf-8-sig"
        )
    )

    result = evaluate_investigation(
        state,
        ground_truth
    )

    print(json.dumps(result, indent=2))


if __name__ == "__main__":

    main()