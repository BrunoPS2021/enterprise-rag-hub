import logging
import os
import tarfile
import tempfile
from pathlib import Path

import httpx

logger = logging.getLogger("enterprise_rag_hub.storage_sync")

SNAPSHOT_OBJECT_NAME = "rag_snapshot.tar.gz"
MAX_FREE_TIER_BYTES = 50 * 1024 * 1024  # 50 MB limite por arquivo no Supabase Free


class SupabaseStorageSync:
    """Sincroniza os diretórios de dados e do ChromaDB com um bucket do Supabase."""

    def __init__(self) -> None:
        self.url = (os.getenv("SUPABASE_URL") or "").strip().rstrip("/")
        self.secret_key = (os.getenv("SUPABASE_SECRET_KEY") or "").strip()
        self.bucket = (os.getenv("SUPABASE_BUCKET") or "").strip()

    @property
    def enabled(self) -> bool:
        return bool(self.url and self.secret_key and self.bucket)

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.secret_key}",
            "apikey": self.secret_key,
        }

    def restore_snapshot(self, data_dir: str, chroma_dir: str) -> bool:
        """Baixa e extrai o snapshot do bucket caso os diretórios locais ainda não existam."""
        if not self.enabled:
            logger.info("Sincronizacao Supabase desativada (variaveis nao configuradas).")
            return False

        data_path = Path(data_dir)
        chroma_path = Path(chroma_dir)

        # Se já existem arquivos persistidos localmente, não sobrescreve sem necessidade
        has_existing_data = data_path.exists() and any(data_path.iterdir())
        has_existing_chroma = chroma_path.exists() and any(chroma_path.iterdir())
        if has_existing_data and has_existing_chroma:
            logger.info("Diretorios locais ja possuem dados; pulando restauracao.")
            return False

        download_url = f"{self.url}/storage/v1/object/{self.bucket}/{SNAPSHOT_OBJECT_NAME}"
        try:
            with httpx.Client(timeout=60.0) as client:
                resp = client.get(download_url, headers=self._headers())

            if resp.status_code == 404:
                logger.info("Nenhum snapshot encontrado no bucket '%s' ainda.", self.bucket)
                return False

            resp.raise_for_status()

            data_path.mkdir(parents=True, exist_ok=True)
            chroma_path.mkdir(parents=True, exist_ok=True)

            with tempfile.NamedTemporaryFile(suffix=".tar.gz", delete=False) as tmp:
                tmp.write(resp.content)
                tmp_path = Path(tmp.name)

            try:
                with tarfile.open(tmp_path, "r:gz") as tar:
                    for member in tar.getmembers():
                        if member.name.startswith("data/"):
                            rel = Path(member.name).relative_to("data")
                            target = data_path / rel
                        elif member.name.startswith("chroma/"):
                            rel = Path(member.name).relative_to("chroma")
                            target = chroma_path / rel
                        else:
                            continue

                        # Proteção básica contra path traversal
                        base_root = data_path.resolve() if member.name.startswith("data/") else chroma_path.resolve()
                        resolved_target = target.resolve()
                        if base_root != resolved_target and base_root not in resolved_target.parents:
                            continue

                        if member.isdir():
                            target.mkdir(parents=True, exist_ok=True)
                        elif member.isfile():
                            target.parent.mkdir(parents=True, exist_ok=True)
                            extracted = tar.extractfile(member)
                            if extracted is not None:
                                target.write_bytes(extracted.read())
            finally:
                tmp_path.unlink(missing_ok=True)

            logger.info("Snapshot restaurado com sucesso de '%s'.", self.bucket)
            return True
        except Exception as exc:
            logger.warning("Falha ao restaurar snapshot do Supabase (seguindo sem ele): %s", exc)
            return False

    def push_snapshot(self, data_dir: str, chroma_dir: str) -> bool:
        """Compacta DATA_DIR e CHROMA_DIR e envia para o bucket do Supabase."""
        if not self.enabled:
            return False

        data_path = Path(data_dir)
        chroma_path = Path(chroma_dir)

        try:
            with tempfile.NamedTemporaryFile(suffix=".tar.gz", delete=False) as tmp:
                tmp_path = Path(tmp.name)

            try:
                with tarfile.open(tmp_path, "w:gz") as tar:
                    if data_path.exists():
                        for file_path in sorted(data_path.rglob("*")):
                            if file_path.is_file():
                                arcname = f"data/{file_path.relative_to(data_path).as_posix()}"
                                tar.add(file_path, arcname=arcname)
                    if chroma_path.exists():
                        for file_path in sorted(chroma_path.rglob("*")):
                            if file_path.is_file():
                                arcname = f"chroma/{file_path.relative_to(chroma_path).as_posix()}"
                                tar.add(file_path, arcname=arcname)

                archive_bytes = tmp_path.read_bytes()
            finally:
                tmp_path.unlink(missing_ok=True)

            size_bytes = len(archive_bytes)
            if size_bytes > MAX_FREE_TIER_BYTES:
                logger.warning(
                    "Snapshot (%d bytes) excede o limite recomendado de 50 MB do plano gratuito; upload ignorado.",
                    size_bytes,
                )
                return False

            upload_url = f"{self.url}/storage/v1/object/{self.bucket}/{SNAPSHOT_OBJECT_NAME}"
            headers = {
                **self._headers(),
                "Content-Type": "application/gzip",
                "x-upsert": "true",
            }

            with httpx.Client(timeout=60.0) as client:
                # Tenta PUT para sobrescrever se já existir; se não existir, faz POST
                resp = client.put(upload_url, headers=headers, content=archive_bytes)
                if resp.status_code in (400, 404):
                    resp = client.post(upload_url, headers=headers, content=archive_bytes)
                resp.raise_for_status()

            logger.info("Snapshot enviado para '%s' (%d bytes).", self.bucket, size_bytes)
            return True
        except Exception as exc:
            logger.warning("Falha ao enviar snapshot para o Supabase: %s", exc)
            return False


storage_sync = SupabaseStorageSync()