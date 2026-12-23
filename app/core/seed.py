"""Languages, emergency text, and (demo mode only) clearly labelled samples."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import tables as t
from app.services.language_manager import LANGUAGES

SIGNS = [("HELP", "مساعدة"), ("DOCTOR", "طبيب"), ("WATER", "ماء")]
EMERGENCY = ["أحتاج إلى مساعدة", "اتصل بالإسعاف", "أنا أصم", "أشعر بألم"]


def seed(db: Session) -> None:
    if db.scalar(select(t.Language).limit(1)) is None:
        for code, (en, ar) in LANGUAGES.items():
            db.add(t.Language(code=code, name_en=en, name_ar=ar))
            db.add_all(t.EmergencyPhrase(language=code, text_ar=x) for x in EMERGENCY)
        db.commit()
    if get_settings().app_mode == "demo" and db.scalar(select(t.Sign).limit(1)) is None:
        for code in LANGUAGES:
            signs = [t.Sign(language=code, gloss=g, word_ar=a, is_demo=True,
                            description="بيانات تجريبية: لا تحتوي على وصف معتمد للإشارة.")
                     for g, a in SIGNS]
            db.add_all(signs)
            db.flush()
            db.add(t.Lesson(language=code, level="beginner", order=1, title_ar="درس تجريبي: كلمات أساسية",
                            objectives=["التعرف على ثلاث كلمات"], content="محتوى تجريبي",
                            sign_ids=[s.id for s in signs], is_demo=True))
        db.commit()
