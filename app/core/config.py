# from functools import lru_cache

# from pydantic_settings import BaseSettings, SettingsConfigDict


# class Settings(BaseSettings):
#     model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=True)

#     APP_NAME: str = "HRMS Backend"
#     ENVIRONMENT: str = "development"
#     DEBUG: bool = True
#     API_V1_PREFIX: str = "/api/v1"

#     ALGORITHM: str = "HS256"
#     ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 day

#     MYSQL_HOST: str = "localhost"
#     MYSQL_PORT: int = 3306
#     MYSQL_USER: str = "root"
#     MYSQL_DB: str = "app"

#     CORS_ORIGINS: list[str] = [
#         "http://localhost:3000",
#         "http://localhost:5173",
#         "http://localhost:5174",
#         "http://127.0.0.1:3000",
#         "http://127.0.0.1:5173",
#         "http://127.0.0.1:5174"

#     ]

#     # Auto-seeded on startup
#     SUPER_ADMIN_NAME: str = "Super Admin"
#     SUPER_ADMIN_EMAIL: str = "superadmin@hrms.com"
#     SUPER_ADMIN_PASSWORD: str = "SuperAdmin@123"

#     @property
#     def database_url(self) -> str:
#         return (
#             f"mysql+aiomysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}"
#             f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DB}?charset=utf8mb4"
#         )

#     @property
#     def is_production(self) -> bool:
#         return self.ENVIRONMENT == "production"


# @lru_cache
# def get_settings() -> Settings:
#     return Settings()


# settings = get_settings()


# from functools import lru_cache

# from pydantic_settings import BaseSettings, SettingsConfigDict


# class Settings(BaseSettings):
#     model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=True)

#     APP_NAME: str = "HRMS Backend"
#     ENVIRONMENT: str = "development"
#     DEBUG: bool = True
#     API_V1_PREFIX: str = "/api/v1"

#     ALGORITHM: str = "HS256"
#     ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

#     MYSQL_HOST: str = "127.0.0.1"
#     MYSQL_PORT: int = 3306
#     MYSQL_USER: str = "u861150102_spydhrms"
#     MYSQL_PASSWORD: str = "Spydhrms@2026"
#     MYSQL_DB: str = "u861150102_hrms"

#     MYSQL_SCHEMA: str = "app"
#     MYSQL_CHARSET: str = "utf8mb4"
#     MYSQL_COLLATION: str = "utf8mb4_unicode_ci"

#     CORS_ORIGINS: list[str] = [
#         "http://localhost:3000",
#         "http://localhost:5173",
#         "http://localhost:5174",
#         "http://127.0.0.1:3000",
#         "http://127.0.0.1:5173",
#         "http://127.0.0.1:5174",
#         "https://www.hrms.spydtech.com",
#         "https://www.api.hrms.spydtech.com",
#     ]

#     SUPER_ADMIN_NAME: str = "Super Admin"
#     SUPER_ADMIN_EMAIL: str = "superadmin@hrms.com"
#     SUPER_ADMIN_PASSWORD: str = "SuperAdmin@123"

#     @property
#     def database_url(self) -> str:
#         # NOTE: aiomysql does NOT accept `collation` as a connect() kwarg.
#         # Collation is applied per-connection via a "connect" event listener
#         # (see app/db/session.py). Only pass `charset` here.
#         return (
#             f"mysql+aiomysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}"
#             f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DB}"
#             f"?charset={self.MYSQL_CHARSET}"
#         )

#     @property
#     def is_production(self) -> bool:
#         return self.ENVIRONMENT == "production"


# @lru_cache
# def get_settings() -> Settings:
#     return Settings()


# settings = get_settings()



# from functools import lru_cache
# from urllib.parse import quote_plus  # 👈 Added to fix the '@' in password
# from pydantic import field_validator
# from pydantic_settings import BaseSettings, SettingsConfigDict


# class Settings(BaseSettings):
#     model_config = SettingsConfigDict(
#         env_file=".env", 
#         extra="ignore", 
#         case_sensitive=True
#     )

#     APP_NAME: str = "HRMS Backend"
#     ENVIRONMENT: str = "development"
#     DEBUG: bool = True
#     API_V1_PREFIX: str = "/api/v1"

#     ALGORITHM: str = "HS256"
#     ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

#     # Default values will be overridden by .env
#     MYSQL_HOST: str = "127.0.0.1" 
#     MYSQL_PORT: int = 3306
#     MYSQL_USER: str = "u861150102_spydhrms"
#     MYSQL_PASSWORD: str = "Spydhrms@2026"
#     MYSQL_DB: str = "u861150102_hrms"

#     MYSQL_SCHEMA: str = "app"
#     MYSQL_CHARSET: str = "utf8mb4"
#     MYSQL_COLLATION: str = "utf8mb4_unicode_ci"

#     CORS_ORIGINS: list[str] = [
#         "http://localhost:3000",
#         "http://localhost:5173",
#         "https://www.hrms.spydtech.com",
#         "https://www.api.hrms.spydtech.com",
#     ]

#     SUPER_ADMIN_NAME: str = "Super Admin"
#     SUPER_ADMIN_EMAIL: str = "superadmin@hrms.com"
#     SUPER_ADMIN_PASSWORD: str = "SuperAdmin@123"

#     @field_validator("CORS_ORIGINS", mode="before")
#     @classmethod
#     def assemble_cors_origins(cls, v: str | list[str]) -> list[str] | str:
#         """Allow comma-separated strings or JSON arrays in .env"""
#         if isinstance(v, str):
#             if v.startswith("[") and v.endswith("]"):
#                 import json
#                 try:
#                     return json.loads(v)
#                 except json.JSONDecodeError:
#                     v = v.strip("[]")
#             return [i.strip().strip('"').strip("'") for i in v.split(",")]
#         elif isinstance(v, list):
#             return v
#         raise ValueError(v)

#     @property
#     def database_url(self) -> str:
#         # 👇 quote_plus safely encodes the '@' and special characters
#         safe_user = quote_plus(self.MYSQL_USER)
#         safe_password = quote_plus(self.MYSQL_PASSWORD)
        
#         return (
#             f"mysql+aiomysql://{safe_user}:{safe_password}"
#             f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DB}"
#             f"?charset={self.MYSQL_CHARSET}"
#         )

#     @property
#     def is_production(self) -> bool:
#         return self.ENVIRONMENT == "production"


# @lru_cache
# def get_settings() -> Settings:
#     return Settings()


# settings = get_settings()





# from functools import lru_cache
# from urllib.parse import quote_plus
# from pydantic import field_validator
# from pydantic_settings import BaseSettings, SettingsConfigDict


# class Settings(BaseSettings):
#     model_config = SettingsConfigDict(
#         env_file=".env", 
#         extra="ignore", 
#         case_sensitive=True
#     )

#     APP_NAME: str = "HRMS Backend"
#     ENVIRONMENT: str = "production"
#     DEBUG: bool = False
#     API_V1_PREFIX: str = "/api/v1"

#     ALGORITHM: str = "HS256"
#     ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

#     MYSQL_HOST: str = "auth-db1983.hstgr.io"
#     MYSQL_PORT: int = 3306
#     MYSQL_USER: str = "u861150102_spydhrms"
#     MYSQL_PASSWORD: str = "Spydhrms@2026"
#     MYSQL_DB: str = "u861150102_hrms"

#     MYSQL_SCHEMA: str = "app"
#     MYSQL_CHARSET: str = "utf8mb4"
#     MYSQL_COLLATION: str = "utf8mb4_unicode_ci"

#     CORS_ORIGINS: list[str] = [
#         "https://www.hrms.spydtech.com",
#         "https://www.api.hrms.spydtech.com",
#         "https://hrms.spydtech.com",
#         "https://api.hrms.spydtech.com",
#     ]

#     SUPER_ADMIN_NAME: str = "Super Admin"
#     SUPER_ADMIN_EMAIL: str = "superadmin@hrms.com"
#     SUPER_ADMIN_PASSWORD: str = "SuperAdmin@123"

#     @field_validator("CORS_ORIGINS", mode="before")
#     @classmethod
#     def assemble_cors_origins(cls, v: str | list[str]) -> list[str] | str:
#         if isinstance(v, str):
#             if v.startswith("[") and v.endswith("]"):
#                 import json
#                 try:
#                     return json.loads(v)
#                 except json.JSONDecodeError:
#                     v = v.strip("[]")
#             return [i.strip().strip('"').strip("'") for i in v.split(",")]
#         elif isinstance(v, list):
#             return v
#         raise ValueError(v)

#     @property
#     def database_url(self) -> str:
#         safe_user = quote_plus(self.MYSQL_USER)
#         safe_password = quote_plus(self.MYSQL_PASSWORD)
#         return (
#             f"mysql+aiomysql://{safe_user}:{safe_password}"
#             f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DB}"
#             f"?charset={self.MYSQL_CHARSET}"
#         )

#     @property
#     def is_production(self) -> bool:
#         return self.ENVIRONMENT == "production"


# @lru_cache
# def get_settings() -> Settings:
#     return Settings()


# settings = get_settings()




# from functools import lru_cache
# from urllib.parse import quote_plus
# from pydantic import field_validator
# from pydantic_settings import BaseSettings, SettingsConfigDict

# class Settings(BaseSettings):
#     model_config = SettingsConfigDict(
#         env_file=".env", 
#         extra="ignore", 
#         case_sensitive=True
#     )

#     APP_NAME: str = "HRMS Backend"
#     ENVIRONMENT: str = "production"
#     DEBUG: bool = False
#     API_V1_PREFIX: str = "/api/v1"

#     ALGORITHM: str = "HS256"
#     ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

#     # MYSQL_HOST: str = "auth-db1983.hstgr.io"
#     # MYSQL_PORT: int = 3306
#     # MYSQL_USER: str = "u861150102_spydhrms"
#     # MYSQL_PASSWORD: str = "Spydhrms@2026"
#     # MYSQL_DB: str = "u861150102_hrms"

#     MYSQL_HOST: str = "localhost"
#     MYSQL_PORT: int = 3306
#     MYSQL_USER: str = "root"
#     MYSQL_DB: str = "app"
#     MYSQL_SCHEMA: str = "app"
#     MYSQL_CHARSET: str = "utf8mb4"
#     MYSQL_COLLATION: str = "utf8mb4_unicode_ci"

#     CORS_ORIGINS: list[str] = [
#         "http://localhost:3000",
#         "http://localhost:5173",
#         "http://localhost:5174",
#         "http://127.0.0.1:3000",
#         "http://127.0.0.1:5173",
#         "http://127.0.0.1:5174",
#         "https://www.hrms.spydtech.com",
#         "https://hrms.spydtech.com",
#         "https://www.api.hrms.spydtech.com",
#         "https://api.hrms.spydtech.com",
#     ]

#     SUPER_ADMIN_NAME: str = "Super Admin"
#     SUPER_ADMIN_EMAIL: str = "admin@spyd-tech.com"

#     @field_validator("CORS_ORIGINS", mode="before")
#     @classmethod
#     def assemble_cors_origins(cls, v: str | list[str]) -> list[str] | str:
#         if isinstance(v, str):
#             if v.startswith("[") and v.endswith("]"):
#                 import json
#                 try:
#                     return json.loads(v)
#                 except json.JSONDecodeError:
#                     v = v.strip("[]")
#             return [i.strip().strip('"').strip("'") for i in v.split(",")]
#         elif isinstance(v, list):
#             return v
#         raise ValueError(v)

#     @property
#     def database_url(self) -> str:
#         safe_user = quote_plus(self.MYSQL_USER)
#         safe_password = quote_plus(self.MYSQL_PASSWORD)
#         return (
#             f"mysql+aiomysql://{safe_user}:{safe_password}"
#             f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DB}"
#             f"?charset={self.MYSQL_CHARSET}"
#         )

#     @property
#     def is_production(self) -> bool:
#         return self.ENVIRONMENT == "production"

# @lru_cache
# def get_settings() -> Settings:
#     return Settings()

# settings = get_settings()




# # app/core/config.py
# from functools import lru_cache
# from urllib.parse import quote_plus

# from pydantic import field_validator
# from pydantic_settings import BaseSettings, SettingsConfigDict


# class Settings(BaseSettings):
#     model_config = SettingsConfigDict(
#         env_file=".env", extra="ignore", case_sensitive=True,
#     )

#     APP_NAME: str = "HRMS Backend"
#     ENVIRONMENT: str = "production"
#     DEBUG: bool = False
#     API_V1_PREFIX: str = "/api/v1"

#     ALGORITHM: str = "HS256"
#     ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

#     MYSQL_HOST: str = "localhost"
#     MYSQL_PORT: int = 3306
#     MYSQL_USER: str = "root"
#     MYSQL_DB: str = "app"
#     MYSQL_SCHEMA: str = "app"
#     MYSQL_CHARSET: str = "utf8mb4"
#     MYSQL_COLLATION: str = "utf8mb4_unicode_ci"

#     CORS_ORIGINS: list[str] = [
#         "http://localhost:3000", "http://localhost:5173", "http://localhost:5174",
#         "http://127.0.0.1:3000", "http://127.0.0.1:5173", "http://127.0.0.1:5174",
#         "https://www.hrms.spydtech.com", "https://hrms.spydtech.com",
#         "https://www.api.hrms.spydtech.com", "https://api.hrms.spydtech.com",
#     ]

#     SUPER_ADMIN_NAME: str = "Super Admin"
#     SUPER_ADMIN_EMAIL: str = "admin@spyd-tech.com"

#     # ---- AI (Gemini) ----
#     GEMINI_API_KEY: str | None = None
#     GEMINI_MODEL: str = "gemini-2.0-flash-exp"
#     ENABLE_AI_MESSAGES: bool = True

#     # ---- Sending (Gmail SMTP) ----
#     SMTP_HOST: str = "spydtech09@gmail.com"
#     SMTP_PORT: int = 587
#     SMTP_USER: str | None = None
#     SMTP_PASSWORD: str | None = None
#     SMTP_FROM_EMAIL: str = "spydtech09@gmail.com"
#     SMTP_FROM_NAME: str = "HR Team"
#     ENABLE_AUTO_EMAIL: bool = True

#     # ---- Social posting (optional) ----
#     ENABLE_SOCIAL_POSTING: bool = False
#     BUFFER_ACCESS_TOKEN: str | None = None
#     BUFFER_PROFILE_IDS: str | None = None
#     LINKEDIN_ACCESS_TOKEN: str | None = None
#     LINKEDIN_AUTHOR_URN: str | None = None
#     TWITTER_BEARER_TOKEN: str | None = None

#     PUBLIC_CAREERS_URL: str = "http://localhost:5173/careers"

#     @field_validator("CORS_ORIGINS", mode="before")
#     @classmethod
#     def assemble_cors_origins(cls, v):
#         if isinstance(v, str):
#             if v.startswith("[") and v.endswith("]"):
#                 import json
#                 try:
#                     return json.loads(v)
#                 except json.JSONDecodeError:
#                     v = v.strip("[]")
#             return [i.strip().strip('"').strip("'") for i in v.split(",")]
#         if isinstance(v, list):
#             return v
#         raise ValueError(v)

#     @property
#     def database_url(self) -> str:
#         return (
#             f"mysql+aiomysql://{quote_plus(self.MYSQL_USER)}:{quote_plus(self.MYSQL_PASSWORD)}"
#             f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DB}"
#             f"?charset={self.MYSQL_CHARSET}"
#         )

#     @property
#     def is_production(self) -> bool:
#         return self.ENVIRONMENT == "production"


# @lru_cache
# def get_settings() -> Settings:
#     return Settings()


# settings = get_settings()



# Local setup
# app/core/config.py
from functools import lru_cache
from urllib.parse import quote_plus

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", extra="ignore", case_sensitive=True,
    )

    APP_NAME: str = "HRMS Backend"
    ENVIRONMENT: str = "production"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

    MYSQL_HOST: str = "localhost"
    MYSQL_PORT: int = 3306
    MYSQL_USER: str = "root"
    MYSQL_PASSWORD: str
    MYSQL_DB: str = "RUBICHRMS"
    MYSQL_SCHEMA: str = "RUBICHRMS"
    MYSQL_CHARSET: str = "utf8mb4"
    MYSQL_COLLATION: str = "utf8mb4_unicode_ci"
    KAFKA_BOOTSTRAP_SERVERS: str | None = None
    KAFKA_LOCATION_TOPIC: str = "hrms.employee-locations"

    CORS_ORIGINS: list[str] = [
        "http://localhost:3000", 
        "http://localhost:5173", 
        "http://localhost:5174",  # ✅ Ensure this is here
        "http://127.0.0.1:3000",
        "http://192.168.29.173:5174", 
        "http://172.22.48.1:5174",
        "http://127.0.0.1:5173", 
        "http://127.0.0.1:5174",
        "https://www.hrms.spydtech.com", 
        "https://hrms.spydtech.com",
        "https://www.api.hrms.spydtech.com", 
        "https://api.hrms.spydtech.com",
        "https://www.rubichr.com",
        "https://rubichr.com",
        "https://api.rubichr.com",
        ""
    ]


    SUPER_ADMIN_NAME: str = "Super Admin"
    SUPER_ADMIN_EMAIL: str = "admin@spyd-tech.com"
    SUPER_ADMIN_PASSWORD: str
    N8N_ONBOARDING_WEBHOOK_URL: str | None = None
    N8N_WEBHOOK_TOKEN: str | None = None
    N8N_SOCIAL_WEBHOOK_URL: str | None = None
    N8N_SOCIAL_WEBHOOK_TOKEN: str | None = None
    N8N_SOCIAL_SCHEDULER_ONLY: bool = False
    SOCIAL_HUB_PUBLIC_URL: str | None = None
    # Comma-separated owner mailboxes that receive tenant payment-due alerts.
    OWNER_NOTIFICATION_EMAILS: str = ""

    @property
    def owner_notification_emails(self) -> list[str]:
        raw = self.OWNER_NOTIFICATION_EMAILS or self.SUPER_ADMIN_EMAIL
        return [e.strip() for e in raw.split(",") if e.strip()]
    
    # ---- Razorpay Integration ----
    RAZORPAY_KEY_ID: str | None = None
    RAZORPAY_KEY_SECRET: str | None = None
    RAZORPAY_WEBHOOK_SECRET: str | None = None

    # ---- AI (Gemini) ----
    GEMINI_API_KEY: str | None = None
    GEMINI_MODEL: str = "gemini-2.0-flash"     # ← was gemini-2.0-flash-exp (404)
    ENABLE_AI_MESSAGES: bool = True
    ENABLE_RAG_ASSISTANT: bool = True
    GEMINI_EMBEDDING_MODEL: str = "gemini-embedding-001"
    GEMINI_EMBEDDING_DIMENSION: int = 768
    # QDRANT_URL: str = "http://localhost:6333"
    QDRANT_URL: str = "http://rubichr.com:6333"
    QDRANT_API_KEY: str | None = None
    QDRANT_COLLECTION: str = "hrms_company_documents"
    RAG_RETRIEVAL_LIMIT: int = 6
    RAG_MIN_SCORE: float = 0.35

    # ---- Sending (Gmail SMTP) ----
    SMTP_HOST: str = "smtp.gmail.com"           # ← was spydtech09@gmail.com (invalid)
    SMTP_PORT: int = 587
    SMTP_USER: str | None = None
    SMTP_PASSWORD: str | None = None
    SMTP_FROM_EMAIL: str = "noreply@example.com"
    SMTP_FROM_NAME: str = "HR Team"
    ENABLE_AUTO_EMAIL: bool = True

    # ---- Social posting (optional) ----
    ENABLE_SOCIAL_POSTING: bool = False
    SOCIAL_HUB_DEMO_MODE: bool = False
    BUFFER_ACCESS_TOKEN: str | None = None
    BUFFER_PROFILE_IDS: str | None = None
    LINKEDIN_ACCESS_TOKEN: str | None = None
    LINKEDIN_AUTHOR_URN: str | None = None
    LINKEDIN_API_VERSION: str = "202611"
    TWITTER_BEARER_TOKEN: str | None = None

    # PUBLIC_CAREERS_URL: str = "http://localhost:5173/careers"
    PUBLIC_CAREERS_URL: str = "https://www.rubichr.com/careers"
    SOCIAL_HUB_PUBLIC_URL: str | None = "https://api.rubichr.com"

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v):
        if isinstance(v, str):
            if v.startswith("[") and v.endswith("]"):
                import json
                try:
                    return json.loads(v)
                except json.JSONDecodeError:
                    v = v.strip("[]")
            return [i.strip().strip('"').strip("'") for i in v.split(",")]
        if isinstance(v, list):
            return v
        raise ValueError(v)

    @property
    def database_url(self) -> str:
        return (
            f"mysql+aiomysql://{quote_plus(self.MYSQL_USER)}:{quote_plus(self.MYSQL_PASSWORD)}"
            f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DB}"
            f"?charset={self.MYSQL_CHARSET}"
        )

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()



# #Live setup
# # app/core/config.py
# from functools import lru_cache
# from urllib.parse import quote_plus

# from pydantic import field_validator
# from pydantic_settings import BaseSettings, SettingsConfigDict


# class Settings(BaseSettings):
#     model_config = SettingsConfigDict(
#         env_file=".env",
#         extra="ignore",
#         case_sensitive=True,
#     )

#     APP_NAME: str = "HRMS Backend"
#     ENVIRONMENT: str = "production"
#     DEBUG: bool = False
#     API_V1_PREFIX: str = "/api/v1"

#     ALGORITHM: str = "HS256"
#     ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

#     # ---- Database (live cPanel MySQL) ----
#     MYSQL_HOST: str = "auth-db1983.hstgr.io"
#     MYSQL_PORT: int = 3306
#     MYSQL_USER: str = "u861150102_spydhrms"
#     MYSQL_PASSWORD: str = "Spydhrms@2026"
#     MYSQL_DB: str = "u861150102_hrms"
#     MYSQL_SCHEMA: str = "u861150102_hrms"
#     MYSQL_CHARSET: str = "utf8mb4"
#     MYSQL_COLLATION: str = "utf8mb4_unicode_ci"

#     CORS_ORIGINS: list[str] = [
#         "http://localhost:3000",
#         "http://localhost:5173",
#         "http://localhost:5174",
#         "http://127.0.0.1:3000",
#         "http://127.0.0.1:5173",
#         "http://127.0.0.1:5174",
#         "https://www.hrms.spydtech.com",
#         "https://hrms.spydtech.com",
#         "https://www.api.hrms.spydtech.com",
#         "https://api.hrms.spydtech.com",
#     ]

#     SUPER_ADMIN_NAME: str = "Super Admin"
#     SUPER_ADMIN_EMAIL: str = "admin@spyd-tech.com"

#     # ---- AI (Gemini) ----
#     GEMINI_API_KEY: str | None = None
#     GEMINI_MODEL: str = "gemini-2.0-flash"
#     ENABLE_AI_MESSAGES: bool = True

#     # ---- Sending (Gmail SMTP) ----
#     SMTP_HOST: str = "smtp.gmail.com"
#     SMTP_PORT: int = 587
#     SMTP_USER: str | None = None
#     SMTP_PASSWORD: str | None = None
#     SMTP_FROM_EMAIL: str = "noreply@example.com"
#     SMTP_FROM_NAME: str = "HR Team"
#     ENABLE_AUTO_EMAIL: bool = True

#     # ---- Social posting (optional) ----
#     ENABLE_SOCIAL_POSTING: bool = False
#     BUFFER_ACCESS_TOKEN: str | None = None
#     BUFFER_PROFILE_IDS: str | None = None
#     LINKEDIN_ACCESS_TOKEN: str | None = None
#     LINKEDIN_AUTHOR_URN: str | None = None
#     TWITTER_BEARER_TOKEN: str | None = None

#     PUBLIC_CAREERS_URL: str = "https://hrms.spydtech.com/careers"

#     @field_validator("CORS_ORIGINS", mode="before")
#     @classmethod
#     def assemble_cors_origins(cls, v):
#         if isinstance(v, str):
#             if v.startswith("[") and v.endswith("]"):
#                 import json
#                 try:
#                     return json.loads(v)
#                 except json.JSONDecodeError:
#                     v = v.strip("[]")
#             return [i.strip().strip('"').strip("'") for i in v.split(",") if i.strip()]
#         if isinstance(v, list):
#             return v
#         raise ValueError(v)

#     @property
#     def database_url(self) -> str:
#         return (
#             f"mysql+aiomysql://{quote_plus(self.MYSQL_USER)}:{quote_plus(self.MYSQL_PASSWORD)}"
#             f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DB}"
#             f"?charset={self.MYSQL_CHARSET}"
#         )

#     @property
#     def is_production(self) -> bool:
#         return self.ENVIRONMENT == "production"


# @lru_cache
# def get_settings() -> Settings:
#     return Settings()


# settings = get_settings()