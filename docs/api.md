# API (prefix /api/v1)
Every response: {"success", "status", "mode", "data", "error": {code, message, details} | null}
"User" means the X-User-Id header is required.

| Endpoint | Request | data |
|---|---|---|
| GET /health | - | service |
| GET /languages | - | code, name_en, name_ar, model_status |
| POST /recognition/predict | form: language, consent, file (mp4, webm, json) | tokens, is_demo, model_status |
| POST /translation | json: language, tokens[{gloss, confidence, order}], is_demo | translation_ar, sequence, confidence, uncertain_tokens, processing_status |
| POST /speech/synthesize | json: text | audio_url (null), fallback |
| POST /speech/transcribe | form: consent, file (wav, mp3, webm) | text, is_demo |
| GET /dictionary | ?language&q&limit | signs |
| GET /dictionary/{id} | - | sign |
| GET /lessons | ?language&level | lessons |
| GET /lessons/{id} | - | lesson |
| POST /practice/evaluate (User) | form: language, sign_id, consent, file | status, score, feedback, improve, recommended_next |
| GET /progress (User) | ?language | completed_lessons, favorite_signs, achievements, practice_history, recommended_next |
| POST /progress (User) | json: kind (lesson_completed, favorite_sign), item_id | same as GET |
| POST /conversations (User) | json: language | conversation |
| GET /conversations/{id} (User) | - | conversation, messages |
| POST /conversations/{id}/messages (User) | json: sender (signer, speaker), text, source, is_demo | message |
| GET /emergency/phrases | ?language | text_ar, sign_media_status |

## Example
POST /translation
    {"language":"SSL","tokens":[{"gloss":"ME","confidence":0.9,"order":0},
     {"gloss":"NEED","confidence":0.9,"order":1},{"gloss":"DOCTOR","confidence":0.9,"order":2}]}
Response
    {"success":true,"status":"completed","mode":"demo","error":null,
     "data":{"language":"SSL","translation_ar":"أحتاج إلى طبيب.","sequence":["ME","NEED","DOCTOR"],
     "confidence":0.9,"uncertain_tokens":[],"method":"context_rule","processing_status":"completed","is_demo":false}}
