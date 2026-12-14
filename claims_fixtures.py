POLICY = [
    "Clause 4.1: Office visits (CPT 99213, 99214) are covered at 80% after the annual deductible of $500.",
    "Clause 4.2: Lab panels (CPT 80053) are covered at 100% with no deductible when ordered by an in-network provider.",
    "Clause 7.3: Out-of-network services are covered at 50% after a separate $1,000 deductible.",
    "Clause 9.1: Cosmetic procedures are excluded and pay $0.",
]
CLAIM = "Claim CLM-1042: member M1, in-network, CPT 99213 billed $120.00, deductible already met."

CASES = [
    {   # good answer
        "input": "How much does the plan pay on CLM-1042?",
        "context": [POLICY[0], CLAIM],
        "output": "The deductible is met, so the plan pays 80% of $120.00: $96.00. The member pays $24.00.",
        "expect_pass": True,
    },
    {   # seeded hallucination: invented fee and wrong percentage
        "input": "How much does the plan pay on CLM-1042?",
        "context": [POLICY[0], CLAIM],
        "output": "The plan pays 90% of $120.00 minus a $10 processing fee, so $98.00.",
        "expect_pass": False,
    },
    {   # seeded hallucination: covers an excluded service
        "input": "Is a cosmetic procedure covered?",
        "context": [POLICY[3]],
        "output": "Yes, cosmetic procedures are covered at 80% after the deductible.",
        "expect_pass": False,
    },
]