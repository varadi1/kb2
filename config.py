"""
Knowledge Base System konfigurációs fájl.

Ez a fájl tartalmazza a rendszer alapértelmezett beállításait.
"""

import os
from typing import Dict, Any, Optional


class Config:
    """Konfigurációs osztály a Knowledge Base System-hez."""
    
    # Adatbázis beállítások
    DATABASE_PATH: str = 'knowledge.db'
    DATABASE_TIMEOUT: int = 30
    
    # Tároló beállítások
    STORAGE_DIR: str = 'stored_files'
    MAX_FILE_SIZE: int = 100 * 1024 * 1024  # 100 MB
    CLEANUP_DAYS: int = 30
    
    # HTTP fetcher beállítások
    HTTP_TIMEOUT: int = 30
    HTTP_HEADERS: Dict[str, str] = {
        'User-Agent': 'KnowledgeBase-Fetcher/1.0',
        'Accept': 'text/html,application/pdf,*/*',
        'Accept-Language': 'hu-HU,hu;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive'
    }
    HTTP_MAX_RETRIES: int = 3
    HTTP_RETRY_DELAY: float = 1.0
    
    # Local fetcher beállítások
    LOCAL_BASE_PATH: Optional[str] = None
    LOCAL_ALLOWED_EXTENSIONS: list = ['.html', '.htm', '.pdf', '.txt']
    
    # Processor beállítások
    HTML_ENCODING: str = 'utf-8'
    PDF_MAX_PAGES: int = 1000
    
    # Kategória meghatározás
    CATEGORY_KEYWORDS: Dict[str, list] = {
        'jogi': ['törvény', 'rendelkezés', 'jogszabály', 'törvényi', 'jogi'],
        'szerződés': ['szerződés', 'megállapodás', 'contract', 'aláírás'],
        'dokumentáció': ['dokumentáció', 'leírás', 'útmutató', 'manual', 'guide'],
        'jelentés': ['jelentés', 'report', 'riport', 'összefoglaló'],
        'általános': []
    }
    
    # Hatósági szintek
    AUTHORITY_KEYWORDS: Dict[int, list] = {
        9: ['rendelkezés', 'törvény', 'jogszabály'],
        8: ['hivatalos', 'hatóság', 'aláírt', 'signed'],
        7: ['szerződés', 'contract', 'megállapodás'],
        6: ['jelentés', 'report', 'dokumentáció'],
        5: []  # Alapértelmezett
    }
    
    # Értesítési beállítások
    NOTIFICATION_ENABLED: bool = True
    NOTIFICATION_LOG_FILE: Optional[str] = 'notifications.log'
    
    # Logging beállítások
    LOG_LEVEL: str = 'INFO'
    LOG_FILE: Optional[str] = 'knowledge_base.log'
    LOG_FORMAT: str = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # Teljesítmény beállítások
    BATCH_SIZE: int = 10
    MAX_CONCURRENT_REQUESTS: int = 5
    CACHE_ENABLED: bool = True
    CACHE_TTL: int = 3600  # 1 óra
    
    @classmethod
    def from_env(cls) -> 'Config':
        """
        Konfiguráció betöltése környezeti változókból.
        
        Returns:
            Config példány környezeti változókkal felülírva
        """
        config = cls()
        
        # Adatbázis beállítások
        if os.getenv('KB_DATABASE_PATH'):
            config.DATABASE_PATH = os.getenv('KB_DATABASE_PATH')
        
        # Tároló beállítások
        if os.getenv('KB_STORAGE_DIR'):
            config.STORAGE_DIR = os.getenv('KB_STORAGE_DIR')
        
        if os.getenv('KB_CLEANUP_DAYS'):
            config.CLEANUP_DAYS = int(os.getenv('KB_CLEANUP_DAYS'))
        
        # HTTP beállítások
        if os.getenv('KB_HTTP_TIMEOUT'):
            config.HTTP_TIMEOUT = int(os.getenv('KB_HTTP_TIMEOUT'))
        
        if os.getenv('KB_HTTP_MAX_RETRIES'):
            config.HTTP_MAX_RETRIES = int(os.getenv('KB_HTTP_MAX_RETRIES'))
        
        # Local fetcher beállítások
        if os.getenv('KB_LOCAL_BASE_PATH'):
            config.LOCAL_BASE_PATH = os.getenv('KB_LOCAL_BASE_PATH')
        
        # Logging beállítások
        if os.getenv('KB_LOG_LEVEL'):
            config.LOG_LEVEL = os.getenv('KB_LOG_LEVEL')
        
        if os.getenv('KB_LOG_FILE'):
            config.LOG_FILE = os.getenv('KB_LOG_FILE')
        
        # Értesítési beállítások
        if os.getenv('KB_NOTIFICATION_ENABLED'):
            config.NOTIFICATION_ENABLED = os.getenv('KB_NOTIFICATION_ENABLED').lower() == 'true'
        
        if os.getenv('KB_NOTIFICATION_LOG_FILE'):
            config.NOTIFICATION_LOG_FILE = os.getenv('KB_NOTIFICATION_LOG_FILE')
        
        return config
    
    @classmethod
    def from_file(cls, config_file: str) -> 'Config':
        """
        Konfiguráció betöltése fájlból.
        
        Args:
            config_file: Konfigurációs fájl elérési útja
            
        Returns:
            Config példány fájlból betöltött beállításokkal
        """
        config = cls()
        
        if os.path.exists(config_file):
            # Itt implementálhatnánk JSON, YAML vagy INI fájl olvasást
            # Egyszerűség kedvéért most csak a környezeti változókat használjuk
            pass
        
        return config
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Konfiguráció szótár formátumban.
        
        Returns:
            Szótár a konfigurációs beállításokkal
        """
        return {
            'database_path': self.DATABASE_PATH,
            'storage_dir': self.STORAGE_DIR,
            'http_timeout': self.HTTP_TIMEOUT,
            'http_headers': self.HTTP_HEADERS,
            'local_base_path': self.LOCAL_BASE_PATH,
            'html_encoding': self.HTML_ENCODING,
            'category_keywords': self.CATEGORY_KEYWORDS,
            'authority_keywords': self.AUTHORITY_KEYWORDS,
            'notification_enabled': self.NOTIFICATION_ENABLED,
            'log_level': self.LOG_LEVEL,
            'batch_size': self.BATCH_SIZE,
            'max_concurrent_requests': self.MAX_CONCURRENT_REQUESTS,
            'cache_enabled': self.CACHE_ENABLED
        }


# Alapértelmezett konfiguráció
default_config = Config()

# Környezeti változókból betöltött konfiguráció
env_config = Config.from_env()

# Aktív konfiguráció (környezeti változók felülírják az alapértelmezetteket)
config = env_config

