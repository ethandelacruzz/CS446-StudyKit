#StudyKit CS446 Cloud Computing
Team Members: Ethan Delacruz, Alfredo Gonzales, Chima Ohaechesi

Project Overview:
 StudyKit is a cloud-based study assistant which converts uploaded PDF documents / audio recordings into study materials using AWS cloud services and generative AI (Amazon Bedrock).

 Features:
  PDF and audio file uploads
   Automatic audio transcription 
   AI-generated lecture summaries 
   5 interactive flashcards 
   5 multiple choice questions with answers (quiz)
   Transcript viewing for audios
   Cloud storage for uploaded files and generated results

   System Architecture:
     EC2-hosted frontend with a serverless backend
     The frontend is developed using Streamlit
     AWS Lambda handles backend processing 
     Amazon S3 stores: uploaded files, transcriptions, and generated study materials

     Installation process:
     Clone repo
     Create/activate virtual environment
     Install dependencies: pip install -r requirements.txt
     Run Process following:
     python -m streamlit run frontend/app.py (can be accessed either locally or SSH port when being hosted on EC2)

     Configuration:
     I used AWS credentials and AWS resources for configuration. My deployment involved the use of:
     S3 bucket: cs446-studykit-storage 
     Lambda function: StudyKit-Backend 
     Bedrock model: amazon.nova-micro-v1:0 
     EC2 instance type: t3.micro
     (Along with the needed IAM permissions)

     Experiment:

    The experiment hypothesizes whether reducing the maximum output token limit improves AI generation performance.
    Original baseline: 3,000 maximum output tokens
    Comparison tokens: 2,048 maximum output tokens

    Hypothesis:
     reducing the maximum output token limit from 3000 to 2048 will decrease the median generation latency BY AT LEAST 10% and still have a complete StudyKit as listed by requirements above

    Results:

    Metric          3,000 Tokens            2,048 Tokens
    p50 latency     1.8609s                    1.9005s
    p95 latency     2.9432 s                    2.2275 s 
Output tokens(avg)  616.33                      622.00

Since the median latency increased by approximately 2.13%, our hypothesis was not supported.

Final Report:
Final report includes the architecture diagram, implementation details, changes from the original proposal, experiment, results, and our conclusions.
