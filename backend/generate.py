import boto3  # sdk for python interaction with AWS services

# create a client to communicate with Amazon Bedrock
bedrock = boto3.client(
    "bedrock-runtime",  # service used to run AI models
    region_name="us-east-1"  
)

# function for study material generating based on text from lecture
def generate_study_pack(lecture_text):

    # instructions for model
    # f string for dynamic insertion of text into prompt
    prompt = f"""
    Based on the following lecture:

    {lecture_text}

    Generate:
    1. A short summary
    2. Five flashcards with answers
    3. Five multiple-choice questions with answers
    """

    # send a request to Amazon Bedrock using converse api
    response = bedrock.converse(

        # text only model (approx 3 cents for 1M input tokens)
        modelId="amazon.nova-micro-v1:0",

        # list of messages sent to model
        messages=[
            {
                "role": "user",  # identifies role of sender as user

                # prompt + lec text sent to model for proccessing / generation
                "content": [{"text": prompt}]
            }
        ],

        # ai response config settings
        inferenceConfig={
            "maxTokens": 1024,  # maximum output tokens (cost effeciciency)
            "temperature": 0.0  # minimizes randomness for consistentcy
        }
    )

    # extract / return generated text from AWS Bedrock
    return response["output"]["message"]["content"][0]["text"]


# executed when running generate.py directly
if __name__ == "__main__":

    # sample text used for initial testing
    lecture = """
    Cloud computing provides computing resources over
    the internet. Amazon S3 provides object storage.
    AWS Lambda allows developers to execute code
    without managing servers. Amazon EC2 provides
    virtual machines in the cloud.
    """

    # call function; store generated study materials
    result = generate_study_pack(lecture)

    # display
    print(result)