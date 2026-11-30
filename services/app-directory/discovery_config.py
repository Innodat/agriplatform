"""Directory-owned configuration; generated legacy Auth settings remain untouched."""
from urllib.parse import urlsplit
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

_ROOT = Path(__file__).resolve().parent

class DiscoverySettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=[str(_ROOT/'.env'), str(_ROOT/'.env.local')], extra='ignore', hide_input_in_errors=True)
    access_url: str = 'http://access:8000'
    directory_service_key: str = ''
    app_url_leave: str = 'http://localhost:5180'
    app_publish_leave: bool = False
    app_url_reference: str = 'http://localhost:5198'
    app_publish_reference: bool = False

    @field_validator('access_url')
    @classmethod
    def safe_origin(cls, value):
        try:
            parsed=urlsplit(value)
            port=parsed.port
        except ValueError:
            raise ValueError('Access origin is invalid') from None
        if parsed.scheme not in ('http','https') or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment or parsed.path not in ('','/') or parsed.netloc.endswith(':') or port is not None and not 1<=port<=65535:
            raise ValueError('Access must be an HTTP(S) origin without credentials or path')
        return value.rstrip('/')

settings = DiscoverySettings()
