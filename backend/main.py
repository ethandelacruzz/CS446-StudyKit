
import uuid
 
from backend.storage import get_lecture, save_results
from backend.extract_pdf import extract_pdf_text
from backend.transcribe import (
    start_transcription,
    get_transcription_status,
    get_transcription_text
)
from backend.generate import generate_study_pack
 
 
# generate and save study pack
def create_study_pack(lecture_id, lecture_text):
    if not lecture_text.strip():
        raise ValueError("No lecture text found")
 
    study_pack = generate_study_pack(lecture_text)
 
    results = {
        "lecture_id": lecture_id,
        "transcript": lecture_text,
        "study_pack": study_pack
    }
 
    save_results(lecture_id, results)
 
    return results
 
 
# process uploaded lecture
def process_lecture(key):
    file_format = key.split(".")[-1].lower()
 
    if file_format == "pdf":
        lecture_id = uuid.uuid4().hex
        pdf_bytes = get_lecture(key)
        lecture_text = extract_pdf_text(pdf_bytes)
 
        return create_study_pack(lecture_id, lecture_text)
 
    elif file_format in ["mp3", "wav", "mp4", "m4a", "flac", "ogg"]:
        job_name = start_transcription(key)
 
        return {
            "lecture_id": job_name,
            "status": "IN_PROGRESS"
        }
 
    else:
        raise ValueError("Unsupported file format")
 
 
# check audio transcription and generate results
def process_transcription(job_name):
    status = get_transcription_status(job_name)
 
    if status == "COMPLETED":
        lecture_text = get_transcription_text(job_name)
 
        return create_study_pack(job_name, lecture_text)
 
    return {
        "lecture_id": job_name,
        "status": status
    }

        # AWS Lambda entry point
def lambda_handler(event, context):
    action = event.get("action")

    if action == "process":
        return process_lecture(event["key"])

    elif action == "status":
        return process_transcription(event["lecture_id"])

    else:
        return {"error": "Invalid action"}