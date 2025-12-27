import httpx
import logging
from config.settings import settings

logger = logging.getLogger(__name__)

class BirthDateClient:
    def __init__(self, base_url: str = settings.DUMMY_JSON_URL):
        self.base_url = base_url

    async def fetch_birth_date(self, user_id: str) -> str | None:
        """
        Busca a data de nascimento de um usuário no DummyJSON de forma assíncrona.

        Args:
            user_id (str): O ID do usuário.

        Returns:
            str | None: A data de nascimento do usuário no formato "YYYY-MM-DD" ou None em caso de erro.
        """
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{self.base_url}{user_id}")
                response.raise_for_status()  # Levanta erro se status não for 2xx
                data = response.json()
                return data.get("birthDate")
        except Exception as e:
            logger.error(f"Error fetching birth date for user {user_id}: {e}")
            return None

async def get_birth_date_client() -> BirthDateClient:
    return BirthDateClient()
