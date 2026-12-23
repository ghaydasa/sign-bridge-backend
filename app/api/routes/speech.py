from fastapi import APIRouter, File, Form, UploadFile

from app.schemas.common import SynthesizeIn, ok
from app.services import speech_service
from app.utils.uploads import AUDIO, temp_upload

router = APIRouter()


@router.post("/speech/synthesize")
def synthesize(body: SynthesizeIn):
    return ok(speech_service.synthesize(body.text), "client_fallback")


@router.post("/speech/transcribe")
def transcribe(consent: bool = Form(False), file: UploadFile = File()):
    with temp_upload(file, AUDIO, consent) as path:
        result = speech_service.transcribe(path)
    return ok(result, "demo")
