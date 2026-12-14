import time

from backend.generate import (
    bedrock,
    MODEL_ID,
    MAX_CHARS,
    SYSTEM_PROMPT,
    PROMPT_TEMPLATE
)

# fixed text for every single run of the experiment from an essay i wrote
SAMPLE_TEXT = """
The Consequences of Family Separation
The novel, Enrique’s Journey, discusses the hardships that Enrique faces 
as he travels across Mexico to be reunited with his mother, Lourdes in the 
United States. His mother made the difficult decision to leave her family 
behind in order to provide for a better future, as they were struggling with 
extreme poverty. This is a dilemma that several families face as they navigate 
various social and economic factors in their home country. With the United States 
being a symbol for opportunity and new beginnings, immigrants from all over the 
world come to this country to start a better life. However, the impact of this 
decision can hurt more than it can help. Family separation is not beneficial in the 
long-term because it results in emotional trauma, disrupts family structure, and can contribute to behavioral issues in children. 
The prolonged separation of parents from their children results in emotional 
distress that outweighs the potential of a better future for them. As children, it 
is difficult to understand why this separation occurs and can be hard for children to deal
with. Enrique demonstrates this difficulty as he expresses that, “Her disappearance
is incomprehensible. Enrique’s bewilderment turns to confusion and then to 
adolescent anger”, (Nazario, 29). Enrique is initially confused why his mother had 
left them behind and develops into feelings of anger and resentment as he grows up. 
Through his personal account, the effects of the absence of a parent is not 
short-lived and persists throughout adolescence. This extended period of separation brings 
about serious emotional trauma that progresses over time. Belky, Enrique’s sister, also has trouble 
dealing with the consequences of her mother’s absence.

"""

# exp configurations
TOKEN_LIMITS = [3000, 2048] #max output token being compared
RUNS = 3 # run trials for each token limit

#put studykit pormpt into the prompt template
prompt = PROMPT_TEMPLATE.format(
    lecture_text=SAMPLE_TEXT[:MAX_CHARS]
)
#loop token configurations and run the experiment
for limit in TOKEN_LIMITS:
    for run in range(1, RUNS + 1):

        start = time.perf_counter()

        response = bedrock.converse(
            modelId=MODEL_ID,
            system=[{"text": SYSTEM_PROMPT}],
            messages=[
                {"role": "user", "content": [{"text": prompt}]}
            ],
            inferenceConfig={
                "maxTokens": limit,
                "temperature": 0.0
            }
        )

        latency = time.perf_counter() - start #calculate seconds bedrock took
 
        print(f"\nToken limit: {limit}") #display max token limit for this run
        print(f"Run: {run}") #display run number
        print(f"Latency: {latency:.4f} seconds") #display latency
        print("Input tokens:", response["usage"]["inputTokens"]) #display input tokens
        print("Output tokens:", response["usage"]["outputTokens"]) #display output tokens
        print("Stop reason:", response["stopReason"]) #display stop reason
        print(response["output"]["message"]["content"][0]["text"]) #display generated text