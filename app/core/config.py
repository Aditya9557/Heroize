import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    TRADITION_BONUS: float = float(os.getenv("TRADITION_BONUS", "2.0"))
    THEME_BONUS: float = float(os.getenv("THEME_BONUS", "0.5"))
    MAX_RESULTS: int = int(os.getenv("MAX_RESULTS", "5"))

settings = Settings()
