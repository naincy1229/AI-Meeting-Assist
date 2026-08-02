"""
Storage abstraction. Supports local disk (development) and any S3-compatible
backend (production) behind a single interface, selected via
settings.STORAGE_BACKEND. This keeps upload/download endpoints and Celery
tasks agnostic to where files physically live.
"""
import os
import uuid
from abc import ABC, abstractmethod

from app.core.config import settings


class BaseStorage(ABC):
    @abstractmethod
    def save(self, file_bytes: bytes, filename: str) -> str:
        """Persist bytes and return a storage key/path."""

    @abstractmethod
    def read(self, key: str) -> bytes:
        """Read bytes back from storage."""

    @abstractmethod
    def delete(self, key: str) -> None:
        ...

    @abstractmethod
    def url(self, key: str) -> str:
        """Return a URL (or local path) usable to access the file."""


class LocalStorage(BaseStorage):
    def __init__(self):
        self.base_dir = settings.LOCAL_STORAGE_DIR
        os.makedirs(self.base_dir, exist_ok=True)

    def _full_path(self, key: str) -> str:
        return os.path.join(self.base_dir, key)

    def save(self, file_bytes: bytes, filename: str) -> str:
        ext = filename.rsplit(".", 1)[-1] if "." in filename else "bin"
        key = f"{uuid.uuid4()}.{ext}"
        with open(self._full_path(key), "wb") as f:
            f.write(file_bytes)
        return key

    def read(self, key: str) -> bytes:
        with open(self._full_path(key), "rb") as f:
            return f.read()

    def delete(self, key: str) -> None:
        path = self._full_path(key)
        if os.path.exists(path):
            os.remove(path)

    def url(self, key: str) -> str:
        return self._full_path(key)


class S3Storage(BaseStorage):
    def __init__(self):
        import boto3

        self.bucket = settings.AWS_S3_BUCKET
        self.client = boto3.client(
            "s3",
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION,
            endpoint_url=settings.AWS_S3_ENDPOINT_URL,  # None => real AWS S3
        )

    def save(self, file_bytes: bytes, filename: str) -> str:
        ext = filename.rsplit(".", 1)[-1] if "." in filename else "bin"
        key = f"{uuid.uuid4()}.{ext}"
        self.client.put_object(Bucket=self.bucket, Key=key, Body=file_bytes)
        return key

    def read(self, key: str) -> bytes:
        obj = self.client.get_object(Bucket=self.bucket, Key=key)
        return obj["Body"].read()

    def delete(self, key: str) -> None:
        self.client.delete_object(Bucket=self.bucket, Key=key)

    def url(self, key: str) -> str:
        return self.client.generate_presigned_url(
            "get_object", Params={"Bucket": self.bucket, "Key": key}, ExpiresIn=3600
        )


def get_storage() -> BaseStorage:
    if settings.STORAGE_BACKEND == "s3":
        return S3Storage()
    return LocalStorage()
