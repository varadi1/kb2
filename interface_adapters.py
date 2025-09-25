"""
Interface adapters for existing concrete classes.
These adapters make existing classes implement the interfaces without modification.
"""

from typing import Dict, Any, Optional, List, Tuple, Callable
from interfaces import (
    IKnowledgeStore, IFileStorage, IContentFetcher, 
    IContentProcessor, IFileTypeDetector, INotificationService
)


class KnowledgeStoreAdapter(IKnowledgeStore):
    """
    Adapter that makes KnowledgeStore implement IKnowledgeStore interface.
    This allows us to use the existing KnowledgeStore without modification.
    """
    
    def __init__(self, db_path: str = 'knowledge.db'):
        from knowledge_store import KnowledgeStore
        self._store = KnowledgeStore(db_path)
    
    def save(self, source: str, data: dict) -> None:
        """Save entry metadata."""
        return self._store.save(source, data)
    
    def get(self, source: str) -> Tuple[Optional[str], Optional[str]]:
        """Get entry metadata."""
        return self._store.get(source)
    
    def search(self, category: Optional[str] = None, min_authority: Optional[int] = None) -> List[Tuple[str, str, int]]:
        """Search entries."""
        return self._store.search(category, min_authority)
    
    def close(self) -> None:
        """Close the store."""
        return self._store.close()
    
    def get_all_categories(self) -> List[str]:
        """Get all categories (delegated method)."""
        return self._store.get_all_categories()
    
    def get_stats(self) -> dict:
        """Get statistics (delegated method)."""
        return self._store.get_stats()


class FileStorageAdapter(IFileStorage):
    """
    Adapter that makes FileStorage implement IFileStorage interface.
    """
    
    def __init__(self, base_dir: str = 'stored_files'):
        from file_storage import FileStorage
        self._storage = FileStorage(base_dir)
    
    def save(self, source: str, content: bytes, file_extension: Optional[str] = None) -> str:
        """Save content to file."""
        return self._storage.save(source, content, file_extension)
    
    def get(self, file_path: str) -> Optional[bytes]:
        """Get file content."""
        return self._storage.get(file_path)
    
    def delete(self, file_path: str) -> bool:
        """Delete file."""
        return self._storage.delete(file_path)
    
    def exists(self, file_path: str) -> bool:
        """Check if file exists."""
        return self._storage.exists(file_path)
    
    def get_file_info(self, file_path: str) -> Optional[dict]:
        """Get file info (delegated method)."""
        return self._storage.get_file_info(file_path)
    
    def list_files(self, pattern: Optional[str] = None) -> List[str]:
        """List files (delegated method)."""
        return self._storage.list_files(pattern)
    
    def get_storage_stats(self) -> dict:
        """Get storage stats (delegated method)."""
        return self._storage.get_storage_stats()


class HttpFetcherAdapter(IContentFetcher):
    """
    Adapter that makes HttpFetcher implement IContentFetcher interface.
    """
    
    def __init__(self, timeout: int = 30, headers: Optional[dict] = None):
        from content_fetcher import HttpFetcher
        self._fetcher = HttpFetcher(timeout, headers)
    
    def fetch(self, source: str) -> bytes:
        """Fetch content from source."""
        return self._fetcher.fetch(source)
    
    def can_fetch(self, source: str) -> bool:
        """Check if source can be fetched."""
        return self._fetcher.can_fetch(source)
    
    def fetch_with_metadata(self, source: str) -> tuple:
        """Fetch with metadata (delegated method)."""
        return self._fetcher.fetch_with_metadata(source)


class LocalFetcherAdapter(IContentFetcher):
    """
    Adapter that makes LocalFetcher implement IContentFetcher interface.
    """
    
    def __init__(self, base_path: Optional[str] = None):
        from content_fetcher import LocalFetcher
        self._fetcher = LocalFetcher(base_path)
    
    def fetch(self, source: str) -> bytes:
        """Fetch content from source."""
        return self._fetcher.fetch(source)
    
    def can_fetch(self, source: str) -> bool:
        """Check if source can be fetched."""
        return self._fetcher.can_fetch(source)


class HtmlProcessorAdapter(IContentProcessor):
    """
    Adapter that makes HtmlProcessor implement IContentProcessor interface.
    """
    
    def __init__(self, encoding: str = 'utf-8'):
        from content_processor import HtmlProcessor
        self._processor = HtmlProcessor(encoding)
    
    def process(self, file_path: str) -> Dict[str, Any]:
        """Process file and return metadata."""
        return self._processor.process(file_path)
    
    def can_process(self, file_path: str) -> bool:
        """Check if file can be processed."""
        return self._processor.can_process(file_path)


class PdfProcessorAdapter(IContentProcessor):
    """
    Adapter that makes PdfProcessor implement IContentProcessor interface.
    """
    
    def __init__(self):
        from content_processor import PdfProcessor
        self._processor = PdfProcessor()
    
    def process(self, file_path: str) -> Dict[str, Any]:
        """Process file and return metadata."""
        return self._processor.process(file_path)
    
    def can_process(self, file_path: str) -> bool:
        """Check if file can be processed."""
        return self._processor.can_process(file_path)


class FileTypeDetectorAdapter(IFileTypeDetector):
    """
    Adapter that makes FileTypeDetector implement IFileTypeDetector interface.
    """
    
    def __init__(self):
        from file_type_detector import FileTypeDetector
        self._detector = FileTypeDetector()
    
    def detect_processor_type(self, 
                            source: str, 
                            content_type: Optional[str] = None, 
                            content: Optional[bytes] = None) -> str:
        """Detect processor type for source."""
        return self._detector.detect_processor_type(source, content_type, content)
    
    def detect_from_content_type(self, content_type: str) -> Optional[str]:
        """Detect from content type (delegated method)."""
        return self._detector.detect_from_content_type(content_type)
    
    def detect_from_extension(self, file_path: str) -> Optional[str]:
        """Detect from extension (delegated method)."""
        return self._detector.detect_from_extension(file_path)
    
    def detect_from_content(self, content: bytes) -> Optional[str]:
        """Detect from content (delegated method)."""
        return self._detector.detect_from_content(content)


class NotificationServiceAdapter(INotificationService):
    """
    Adapter that provides notification service functionality.
    """
    
    def __init__(self, callback: Optional[Callable] = None):
        self.callback = callback
    
    def notify(self, notification: Dict[str, Any]) -> None:
        """Send notification."""
        if self.callback:
            try:
                self.callback(notification)
            except Exception as e:
                print(f"Értesítési callback hiba: {str(e)}")
        
        # Also print to console for debugging
        print(f"ÉRTESÍTÉS: {notification.get('title', 'Unknown')} frissült")


class ProcessorRegistry:
    """
    Registry for managing multiple content processors.
    This allows us to inject a collection of processors.
    """
    
    def __init__(self, processors: Dict[str, IContentProcessor]):
        self._processors = processors
    
    def get_processor(self, processor_type: str) -> IContentProcessor:
        """Get processor by type."""
        if processor_type not in self._processors:
            raise ValueError(f"Nincs feldolgozó a {processor_type} típushoz")
        return self._processors[processor_type]
    
    def get_available_types(self) -> List[str]:
        """Get available processor types."""
        return list(self._processors.keys())
    
    def can_process(self, processor_type: str, file_path: str) -> bool:
        """Check if processor can handle file."""
        if processor_type not in self._processors:
            return False
        return self._processors[processor_type].can_process(file_path)


# Factory functions for creating adapters with proper configuration
def create_knowledge_store_adapter(db_path: str = 'knowledge.db') -> IKnowledgeStore:
    """Create a configured KnowledgeStore adapter."""
    return KnowledgeStoreAdapter(db_path)


def create_file_storage_adapter(storage_dir: str = 'stored_files') -> IFileStorage:
    """Create a configured FileStorage adapter."""
    return FileStorageAdapter(storage_dir)


def create_http_fetcher_adapter(timeout: int = 30, headers: Optional[dict] = None) -> IContentFetcher:
    """Create a configured HttpFetcher adapter."""
    return HttpFetcherAdapter(timeout, headers)


def create_local_fetcher_adapter(base_path: Optional[str] = None) -> IContentFetcher:
    """Create a configured LocalFetcher adapter."""
    return LocalFetcherAdapter(base_path)


def create_processor_registry() -> ProcessorRegistry:
    """Create a processor registry with all available processors."""
    processors = {
        'html': HtmlProcessorAdapter(),
        'pdf': PdfProcessorAdapter()
    }
    return ProcessorRegistry(processors)


def create_file_type_detector_adapter() -> IFileTypeDetector:
    """Create a FileTypeDetector adapter."""
    return FileTypeDetectorAdapter()


def create_notification_service_adapter(callback: Optional[Callable] = None) -> INotificationService:
    """Create a NotificationService adapter."""
    return NotificationServiceAdapter(callback)
