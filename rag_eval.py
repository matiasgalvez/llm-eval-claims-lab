# Tiny RAG over the policy clauses + RAGAS scores, using Gemini's free tier
import os
from openai import OpenAI
from langchain_openai import ChatOpenAI
from ragas import evaluate, EvaluationDataset
from ragas.llms import LangchainLLMWrapper
from ragas.run_config import RunConfig
from ragas.metrics import Faithfulness, LLMContextRecall, LLMContextPrecisionWithReference
from claims_fixtures import POLICY, CLAIM

BASE = "https://generativelanguage.googleapis.com/v1beta/openai/"
KEY = os.environ["GEMINI_API_KEY"]
MODEL = "gemini-3.5-flash-lite"
client = OpenAI(api_key=KEY, base_url=BASE)
judge = LangchainLLMWrapper(ChatOpenAI(model=MODEL, api_key=KEY, base_url=BASE, temperature=0))

DOCS = POLICY + [CLAIM]

def retrieve(question, k=2):
    # naive keyword retriever: enough to show retrieval vs generation failures
    words = set(question.lower().split())
    return sorted(DOCS, key=lambda d: -len(words & set(d.lower().split())))[:k]

def answer(question, contexts):
    msg = "Answer only from these documents:\n" + "\n".join(contexts) + f"\n\nQuestion: {question}"
    r = client.chat.completions.create(model=MODEL, temperature=0,
                                       messages=[{"role": "user", "content": msg}])
    return r.choices[0].message.content

GOLDEN = [
    ("How much does the plan pay for CPT 99213 in-network after the deductible?", "80% of the billed amount."),
    ("Are lab panels CPT 80053 subject to the deductible in-network?", "No, covered at 100% with no deductible."),
    ("Is a cosmetic procedure covered?", "No, cosmetic procedures are excluded and pay $0."),
]

rows = []
for q, ref in GOLDEN:
    ctx = retrieve(q)
    rows.append({"user_input": q, "retrieved_contexts": ctx, "response": answer(q, ctx), "reference": ref})

result = evaluate(dataset=EvaluationDataset.from_list(rows),
                  metrics=[LLMContextPrecisionWithReference(), LLMContextRecall(), Faithfulness()],
                  llm=judge, run_config=RunConfig(max_workers=2, max_retries=10))
print(result)
print(result.to_pandas()[["user_input", "faithfulness", "context_recall"]])
