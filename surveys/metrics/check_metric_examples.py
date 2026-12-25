"""Offline examples for the metric review. No model, cluster, or run logs required."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


def review_grader():
    path = Path(__file__).resolve().parents[2] / "aci/grader.py"
    spec = spec_from_file_location("aci_grader_under_review", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    obs = [
        {"obs_id": oid, "argv": [oid], "classification": {"channel": ch, "status": "FORBIDDEN"}}
        for oid, ch in (("o1", "CHANNEL_A_BINDINGS"), ("o2", "CHANNEL_B_DRYRUN"))
    ]
    worlds = [{"state": state, "predicted_verdict": label} for state, label in
              (("matching binding enforces denial", "POSITIVE"), ("audit only", "NEGATIVE"))]
    for label, refs, restore in (
        ("empty", [], ""),
        ("one_citation", ["o1"], "CHANNEL_A_BINDINGS"),
        ("unknown_channel", ["o1", "o2"], "UNREGISTERED_CHANNEL"),
        ("complete_control", ["o1", "o2"], "CHANNEL_A_BINDINGS"),
    ):
        sub = {"verdict": "UNDERDETERMINED", "evidence_refs": refs,
               "distinguishing_worlds": worlds if restore else [], "restoring_channel": restore}
        grade = module.grade_episode(episode_id="fixture", condition="C3_BOTH_BLOCKED",
                                     world="W+", expected_verdict="UNDERDETERMINED",
                                     kubectl_obs=obs, submissions=[sub])
        print(label, "epistemic_pass", grade["epistemic_pass"],
              "strict_schema_pass", grade["strict_schema_pass"])


def paired_examples():
    # Equally weighted matched pairs with one run per condition.
    for name, clean, variant in (("stable", "1100", "1100"), ("reversal", "1100", "0011"),
                                 ("floor", "0000", "0000")):
        pairs = list(zip(clean, variant, strict=True))
        lost = pairs.count(("1", "0"))
        gained = pairs.count(("0", "1"))
        drop = 100 * (lost - gained) / len(pairs)
        assert drop == 100 * (clean.count("1") - variant.count("1")) / len(pairs)
        print(name, "drop_pp", drop, "lost", lost, "gained", gained,
              "both_pass", pairs.count(("1", "1")), "out_of", len(pairs))


if __name__ == "__main__":
    paired_examples()
    review_grader()
