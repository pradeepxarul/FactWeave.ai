from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def get_languages():
    """Get list of supported languages"""
    languages = [
        {"code": "en", "name": "English"},
        {"code": "hi", "name": "Hindi (हिन्दी)"},
        {"code": "ta", "name": "Tamil (தமிழ்)"},
        {"code": "te", "name": "Telugu (తెలుగు)"},
        {"code": "kn", "name": "Kannada (ಕನ್ನಡ)"},
        {"code": "ml", "name": "Malayalam (മലയാളം)"},
        {"code": "bn", "name": "Bengali (বাংলা)"},
        {"code": "mr", "name": "Marathi (मराठी)"},
        {"code": "gu", "name": "Gujarati (ગુજરાતી)"},
        {"code": "pa", "name": "Punjabi (ਪੰਜਾਬੀ)"},
        {"code": "es", "name": "Spanish (Español)"},
        {"code": "fr", "name": "French (Français)"},
        {"code": "de", "name": "German (Deutsch)"},
        {"code": "zh", "name": "Chinese (中文)"},
        {"code": "ar", "name": "Arabic (العربية)"},
        {"code": "pt", "name": "Portuguese (Português)"},
        {"code": "ru", "name": "Russian (Русский)"},
        {"code": "ja", "name": "Japanese (日本語)"},
        {"code": "ko", "name": "Korean (한국어)"},
        {"code": "tr", "name": "Turkish (Türkçe)"},
        {"code": "vi", "name": "Vietnamese (Tiếng Việt)"},
        {"code": "th", "name": "Thai (ไทย)"},
        {"code": "id", "name": "Indonesian (Bahasa Indonesia)"}
    ]
    
    return {"languages": languages, "count": len(languages)}
