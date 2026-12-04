import re
import uuid
import boto3
import json

# create client to communicate with Amazon S3
s3 = boto3.client("s3", region_name="us-east-1")

# S3 bucket for lecture files and study materials
BUCKET_NAME = "cs446-studykit-storage"


# upload lecture file to S3
def upload_lecture(file_path, file_name):

    key = f"lectures/{file_name}"

    s3.upload_file(file_path, BUCKET_NAME, key)

    return key
# Upload lecture bytes 
def upload_lecture_bytes(file_bytes, file_name):
    safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", file_name)
    key = f"lectures/{uuid.uuid4().hex[:8]}_{safe_name}"

    s3.put_object(Bucket = BUCKET_NAME, Key = key, Body=file_bytes)
    return key

# retrieve lecture file from S3
def get_lecture(key):

    response = s3.get_object(
        Bucket=BUCKET_NAME,
        Key=key
    )

    return response["Body"].read()


# save generated study materials to S3
def save_results(lecture_id, study_pack):

    key = f"results/{lecture_id}.json"

    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=key,
        Body=json.dumps(study_pack),
        ContentType="application/json"
    )

    return key


# retrieve generated study materials from S3
def get_results(lecture_id):

    key = f"results/{lecture_id}.json"

    response = s3.get_object(
        Bucket=BUCKET_NAME,
        Key=key
    )

    return json.loads(response["Body"].read())
