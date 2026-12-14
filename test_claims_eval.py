import pytest
from deepeval import assert_test
from deepeval.test_case import LLMTestCase, LLMTestCaseParams
from deepeval.metrics import FaithfulnessMetric, HallucinationMetric, GEval
from claims_fixtures import CASES

payout_correct = GEval(
    name="Payout matches policy",
    criteria=("The dollar amount the plan pays in the actual output must follow exactly from the "
              "policy clauses and claim facts in the context. Any invented fee, percentage or "
              "coverage that the context does not state is a failure."),
    evaluation_params=[LLMTestCaseParams.INPUT, LLMTestCaseParams.ACTUAL_OUTPUT, LLMTestCaseParams.CONTEXT],
    threshold=0.8,
    async_mode=False,
)

@pytest.mark.parametrize("case", [c for c in CASES if c["expect_pass"]])
def test_good_answers_pass(case):
    # HallucinationMetric: 1 = no contradiction, threshold is a minimum (direction changed in this deepeval version)
    tc = LLMTestCase(input=case["input"], actual_output=case["output"],
                     context=case["context"], retrieval_context=case["context"])
    assert_test(tc, [FaithfulnessMetric(threshold=0.9, async_mode=False), HallucinationMetric(threshold=0.8, async_mode=False), payout_correct])

@pytest.mark.parametrize("case", [c for c in CASES if not c["expect_pass"]])
def test_seeded_hallucinations_are_caught(case):
    # Testing the tests: a known-bad answer must fail the metric
    tc = LLMTestCase(input=case["input"], actual_output=case["output"], context=case["context"])
    payout_correct.measure(tc)
    assert payout_correct.score < payout_correct.threshold, payout_correct.reason
