import os
import requests
from abc import ABC, abstractmethod
from typing import Union, Optional
from urllib.parse import urlparse


class ContentFetcher(ABC):
    """
    Absztrakt bázis osztály tartalom lekéréséhez.
    Definiálja a fetch metódus interfészét.
    """
    
    @abstractmethod
    def fetch(self, source: str) -> bytes:
        """
        Lekéri a tartalmat a megadott forrásból.
        
        Args:
            source: Forrás URL vagy fájl elérési út
            
        Returns:
            A lekért tartalom bytes formátumban
            
        Raises:
            NotImplementedError: Ha az implementáció hiányzik
        """
        pass
    
    def can_fetch(self, source: str) -> bool:
        """
        Ellenőrzi, hogy a fetcher képes-e lekérni a megadott forrást.
        
        Args:
            source: Forrás URL vagy fájl elérési út
            
        Returns:
            True ha képes lekérni, False egyébként
        """
        return False


class HttpFetcher(ContentFetcher):
    """
    HTTP/HTTPS forrásokból való tartalom lekérése.
    """
    
    def __init__(self, timeout: int = 30, headers: Optional[dict] = None):
        """
        Inicializálja a HttpFetcher-t.
        
        Args:
            timeout: Kérés timeout másodpercben
            headers: HTTP fejlécek
        """
        self.timeout = timeout
        self.headers = headers or {
            'User-Agent': 'KnowledgeBase-Fetcher/1.0'
        }
    
    def fetch(self, source: str) -> bytes:
        """
        Lekéri a tartalmat HTTP/HTTPS forrásból.
        
        Args:
            source: URL
            
        Returns:
            A lekért tartalom bytes formátumban
            
        Raises:
            requests.RequestException: Ha a kérés sikertelen
        """
        try:
            response = requests.get(source, timeout=self.timeout, headers=self.headers)
            response.raise_for_status()
            return response.content
        except requests.RequestException as e:
            raise requests.RequestException(f"HTTP lekérés sikertelen: {source} - {str(e)}")
    
    def fetch_with_metadata(self, source: str) -> tuple[bytes, dict]:
        """
        Lekéri a tartalmat HTTP/HTTPS forrásból metaadatokkal.
        
        Args:
            source: URL
            
        Returns:
            Tuple: (content, metadata) ahol metadata tartalmazza a content-type-ot
            
        Raises:
            requests.RequestException: Ha a kérés sikertelen
        """
        try:
            response = requests.get(source, timeout=self.timeout, headers=self.headers)
            response.raise_for_status()
            
            metadata = {
                'content_type': response.headers.get('content-type', ''),
                'content_length': response.headers.get('content-length', ''),
                'last_modified': response.headers.get('last-modified', ''),
                'url': response.url
            }
            
            return response.content, metadata
        except requests.RequestException as e:
            raise requests.RequestException(f"HTTP lekérés sikertelen: {source} - {str(e)}")
    
    def can_fetch(self, source: str) -> bool:
        """
        Ellenőrzi, hogy a forrás HTTP/HTTPS URL-e.
        
        Args:
            source: Forrás URL
            
        Returns:
            True ha HTTP/HTTPS URL, False egyébként
        """
        try:
            parsed = urlparse(source)
            return parsed.scheme in ['http', 'https']
        except Exception:
            return False


class LocalFetcher(ContentFetcher):
    """
    Helyi fájlrendszerből való tartalom lekérése.
    """
    
    def __init__(self, base_path: Optional[str] = None):
        """
        Inicializálja a LocalFetcher-t.
        
        Args:
            base_path: Alap elérési út (opcionális)
        """
        self.base_path = base_path
    
    def fetch(self, source: str) -> bytes:
        """
        Lekéri a tartalmat helyi fájlból.
        
        Args:
            source: Fájl elérési út
            
        Returns:
            A fájl tartalma bytes formátumban
            
        Raises:
            FileNotFoundError: Ha a fájl nem található
            IOError: Ha a fájl olvasása sikertelen
        """
        file_path = self._resolve_path(source)
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Fájl nem található: {file_path}")
        
        if not os.path.isfile(file_path):
            raise IOError(f"Az elérési út nem fájl: {file_path}")
        
        try:
            with open(file_path, 'rb') as f:
                return f.read()
        except IOError as e:
            raise IOError(f"Fájl olvasása sikertelen: {file_path} - {str(e)}")
    
    def can_fetch(self, source: str) -> bool:
        """
        Ellenőrzi, hogy a forrás helyi fájl elérési út-e.
        
        Args:
            source: Forrás elérési út
            
        Returns:
            True ha helyi fájl, False egyébként
        """
        try:
            file_path = self._resolve_path(source)
            return os.path.isfile(file_path)
        except Exception:
            return False
    
    def _resolve_path(self, source: str) -> str:
        """
        Feloldja a fájl elérési utat.
        
        Args:
            source: Forrás elérési út
            
        Returns:
            Teljes fájl elérési út
        """
        if self.base_path and not os.path.isabs(source):
            return os.path.join(self.base_path, source)
        return source


class FetcherFactory:
    """
    Factory osztály ContentFetcher példányok létrehozásához.
    """
    
    @staticmethod
    def create_fetcher(fetcher_type: str, **kwargs) -> ContentFetcher:
        """
        Létrehoz egy ContentFetcher példányt a megadott típus alapján.
        
        Args:
            fetcher_type: Fetcher típus ('http' vagy 'local')
            **kwargs: További paraméterek a fetcher-hez
            
        Returns:
            ContentFetcher példány
            
        Raises:
            ValueError: Ha ismeretlen fetcher típus
        """
        if fetcher_type.lower() == 'http':
            return HttpFetcher(**kwargs)
        elif fetcher_type.lower() == 'local':
            return LocalFetcher(**kwargs)
        else:
            raise ValueError(f"Ismeretlen fetcher típus: {fetcher_type}")
    
    @staticmethod
    def auto_detect_fetcher(source: str, **kwargs) -> ContentFetcher:
        """
        Automatikusan detektálja és létrehoz a megfelelő fetcher-t.
        
        Args:
            source: Forrás URL vagy elérési út
            **kwargs: További paraméterek
            
        Returns:
            Megfelelő ContentFetcher példány
        """
        # Próbáljuk meg HTTP fetcher-rel
        http_fetcher = HttpFetcher(**kwargs)
        if http_fetcher.can_fetch(source):
            return http_fetcher
        
        # Próbáljuk meg Local fetcher-rel
        local_fetcher = LocalFetcher(**kwargs)
        if local_fetcher.can_fetch(source):
            return local_fetcher
        
        raise ValueError(f"Nem sikerült detektálni a megfelelő fetcher-t a forráshoz: {source}")

