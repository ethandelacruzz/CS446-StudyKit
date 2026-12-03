import boto3
import uuid
import json
from backend.storage import get_lecture

transcribe = boto3.client("transcribe", region_name="us-east-1")

BUCKET_NAME = "cs446-studykit-storage"


# start transcription job
def start_transcription(key):
    job_name = f"studykit-{uuid.uuid4().hex}"
    file_format = key.split(".")[-1].lower()

    transcribe.start_transcription_job(
        TranscriptionJobName=job_name,
        Media={
            "MediaFileUri": f"s3://{BUCKET_NAME}/{key}"
        },
        MediaFormat=file_format,
        LanguageCode="en-US",
        OutputBucketName=BUCKET_NAME,
        OutputKey=f"transcripts/{job_name}.json"
    )

    return job_name


# check transcription job status
def get_transcription_status(job_name):
    response = transcribe.get_transcription_job(
        TranscriptionJobName=job_name
    )

    return response["TranscriptionJob"]["TranscriptionJobStatus"]


# retrieve transcript text from S3
def get_transcription_text(job_name):
    key = f"transcripts/{job_name}.json"
    data = json.loads(get_lecture(key))

    return data["results"]["transcripts"][0]["transcript"]