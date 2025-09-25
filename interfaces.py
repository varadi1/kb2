"""
Interfaces and abstractions for the Knowledge Base System.
This module defines the contracts that components should follow.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List, Tuple, Callable


class IKnowledgeStore(ABC):
    """Interface for knowledge storage operations."""
    
    @abstractmethod
    def save(self, source: str, data: dict) -> None:
        """Save entry metadata."""
        pass
    
    @abstractmethod
    def get(self, source: str) -> Tuple[Optional[str], Optional[str]]:
        """Get entry metadata."""
        pass
    
    @abstractmethod
    def search(self, category: Optional[str] = None, min_authority: Optional[int] = None) -> List[Tuple[str, str, int]]:
        """Search entries."""
        pass
    
    @abstractmethod
    def close(self) -> None:
        """Close the store."""
        pass


class IFileStorage(ABC):
    """Interface for file storage operations."""
    
    @abstractmethod
    def save(self, source: str, content: bytes, file_extension: Optional[str] = None) -> str:
        """Save content to file."""
        pass
    
    @abstractmethod
    def get(self, file_path: str) -> Optional[bytes]:
        """Get file content."""
        pass
    
    @abstractmethod
    def delete(self, file_path: str) -> bool:
        """Delete file."""
        pass
    
    @abstractmethod
    def exists(self, file_path: str) -> bool:
        """Check if file exists."""
        pass


class IContentFetcher(ABC):
    """Interface for content fetching operations."""
    
    @abstractmethod
    def fetch(self, source: str) -> bytes:
        """Fetch content from source."""
        pass
    
    @abstractmethod
    def can_fetch(self, source: str) -> bool:
        """Check if source can be fetched."""
        pass


class IContentProcessor(ABC):
    """Interface for content processing operations."""
    
    @abstractmethod
    def process(self, file_path: str) -> Dict[str, Any]:
        """Process file and return metadata."""
        pass
    
    @abstractmethod
    def can_process(self, file_path: str) -> bool:
        """Check if file can be processed."""
        pass


class IFileTypeDetector(ABC):
    """Interface for file type detection operations."""
    
    @abstractmethod
    def detect_processor_type(self, 
                            source: str, 
                            content_type: Optional[str] = None, 
                            content: Optional[bytes] = None) -> str:
        """Detect processor type for source."""
        pass


class INotificationService(ABC):
    """Interface for notification operations."""
    
    @abstractmethod
    def notify(self, notification: Dict[str, Any]) -> None:
        """Send notification."""
        pass


class IKnowledgeWatcher(ABC):
    """Interface for knowledge watching operations."""
    
    @abstractmethod
    def check(self, source: str, force_update: bool = False) -> bool:
        """Check source for changes."""
        pass
    
    @abstractmethod
    def search_knowledge(self, 
                        category: Optional[str] = None, 
                        min_authority: Optional[int] = None) -> List[Tuple[str, str, int]]:
        """Search knowledge base."""
        pass
    
    @abstractmethod
    def get_stats(self) -> Dict[str, Any]:
        """Get system statistics."""
        pass
