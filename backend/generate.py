import json
import re

import boto3  # sdk for python interaction with AWS services

# create a client to communicate with Amazon Bedrock
bedrock = boto3.client(
    "bedrock-runtime",  # service used to run AI models
    region_name="us-east-1"
)

MODEL_ID = "amazon.nova-micro-v1:0"  # text only model, very low cost
MAX_CHARS = 200_000  # cap lecture text sent to the model

SYSTEM_PROMPT = (
    "You are a study assistant. You respond with valid JSON only: "
    "no markdown fences, no commentary before or after."
)

PROMPT_TEMPLATE = """Based on the lecture below, produce JSON with exactly this schema:
{{
  "summary": "3-6 bullet points as one string, each line starting with '• '",
  "flashcards": [{{"front": "question or term", "back": "answer or definition"}}],
  "quiz": [
    {{
      "question": "...",
      "options": ["option 1", "option 2", "option 3", "option 4"],
      "answer": "must exactly match one of the options",
      "explanation": "one sentence on why the answer is correct"
    }}
  ]
}}
Include 5 flashcards and 5 multiple-choice questions with 4 options each.

LECTURE:
{lecture_text}
"""


def _parse_json(raw):
    # strip markdown fences if the model adds them anyway
    raw = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.M).strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", raw, re.S)
        if match:
            return json.loads(match.group(0))
        raise


def _validate(pack):
    # make sure output matches what the Streamlit UI expects
    pack.setdefault("summary", "No summary available.")

    pack["flashcards"] = [
        c for c in pack.get("flashcards", [])
        if isinstance(c, dict) and "front" in c and "back" in c
    ]

    quiz = []
    for q in pack.get("quiz", []):
        if (
            isinstance(q, dict)
            and {"question", "options", "answer"} <= q.keys()
            and q["answer"] in q["options"]
        ):
            q.setdefault("explanation", "")
            quiz.append(q)
    pack["quiz"] = quiz

    return pack


# function for study material generating based on text from lecture
def generate_study_pack(lecture_text):
    prompt = PROMPT_TEMPLATE.format(lecture_text=lecture_text[:MAX_CHARS])

    last_error = None

    # retry once in case the model returns malformed JSON
    for _ in range(2):
        response = bedrock.converse(
            modelId=MODEL_ID,
            system=[{"text": SYSTEM_PROMPT}],
            messages=[{"role": "user", "content": [{"text": prompt}]}],
            inferenceConfig={
                "maxTokens": 3000,  # JSON for 5 cards + 5 questions needs more than 1024
                "temperature": 0.0
            }
        )

        raw = response["output"]["message"]["content"][0]["text"]

        try:
            return _validate(_parse_json(raw))
        except (json.JSONDecodeError, KeyError) as e:
            last_error = e

    raise ValueError(f"Model did not return valid JSON: {last_error}")


# executed when running generate.py directly
if __name__ == "__main__":
    lecture = """
    Cloud computing provides computing resources over
    the internet. Amazon S3 provides object storage.
    AWS Lambda allows developers to execute code
    without managing servers. Amazon EC2 provides
    virtual machines in the cloud.
    """

    print(json.dumps(generate_study_pack(lecture), indent=2))
