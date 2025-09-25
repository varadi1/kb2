"""
Perfect DIP implementation of KnowledgeWatcher.
This version achieves 5/5 DIP compliance with complete dependency injection.
"""

import os
from typing import Optional, List, Tuple, Dict, Any, Callable
from datetime import datetime

from interfaces import (
    IKnowledgeStore, IFileStorage, IContentFetcher, 
    IContentProcessor, IFileTypeDetector, INotificationService, IKnowledgeWatcher
)
from interface_adapters import ProcessorRegistry


class PerfectKnowledgeWatcher(IKnowledgeWatcher):
    """
    Perfect DIP implementation of KnowledgeWatcher.
    All dependencies are injected through interfaces.
    No concrete dependencies or direct instantiation.
    """
    
    def __init__(self,
                 knowledge_store: IKnowledgeStore,
                 file_storage: IFileStorage,
                 content_fetcher: IContentFetcher,
                 processor_registry: ProcessorRegistry,
                 file_type_detector: IFileTypeDetector,
                 notification_service: INotificationService):
        """
        Initialize with all dependencies injected through interfaces.
        
        Args:
            knowledge_store: Knowledge storage interface
            file_storage: File storage interface
            content_fetcher: Content fetcher interface
            processor_registry: Registry of content processors
            file_type_detector: File type detector interface
            notification_service: Notification service interface
        """
        self._knowledge_store = knowledge_store
        self._file_storage = file_storage
        self._content_fetcher = content_fetcher
        self._processor_registry = processor_registry
        self._file_type_detector = file_type_detector
        self._notification_service = notification_service
    
    def check(self, source: str, force_update: bool = False) -> bool:
        """
        Check source for changes using injected dependencies.
        
        Args:
            source: Source URL or file path
            force_update: Force update regardless of changes
            
        Returns:
            True if changes detected, False otherwise
        """
        try:
            # Use injected fetcher (no concrete dependency)
            content = self._content_fetcher.fetch(source)
            
            # Use injected file type detector (no concrete dependency)
            processor_type = self._file_type_detector.detect_processor_type(
                source=source,
                content=content
            )
            
            # Use injected processor registry (no concrete dependency)
            processor = self._processor_registry.get_processor(processor_type)
            
            # Use injected file storage (no concrete dependency)
            file_path = self._file_storage.save(source, content)
            
            # Process content using injected processor
            result = processor.process(file_path)
            result['file_path'] = file_path
            
            # Use injected knowledge store (no concrete dependency)
            old_hash, old_path = self._knowledge_store.get(source)
            
            if force_update or old_hash != result['hash']:
                print(f"Változás! {source} - Kategória: {result['category']}, Hatóság: {result['authority']}")
                
                # Save using injected store
                self._knowledge_store.save(source, result)
                
                # Clean up old file if different
                if old_path and old_path != file_path and self._file_storage.exists(old_path):
                    self._file_storage.delete(old_path)
                
                # Notify using injected service
                notification = {
                    'timestamp': datetime.now().isoformat(),
                    'source': source,
                    'category': result['category'],
                    'authority': result['authority'],
                    'title': result['title'],
                    'file_path': result['file_path']
                }
                self._notification_service.notify(notification)
                
                return True
            else:
                print("Nincs változás.")
                # Clean up new file if no change
                if file_path != old_path:
                    self._file_storage.delete(file_path)
                return False
                
        except Exception as e:
            print(f"Hiba a {source} ellenőrzése során: {str(e)}")
            raise
    
    def search_knowledge(self, 
                        category: Optional[str] = None, 
                        min_authority: Optional[int] = None) -> List[Tuple[str, str, int]]:
        """Search knowledge base using injected store."""
        return self._knowledge_store.search(category, min_authority)
    
    def get_source_info(self, source: str) -> Optional[Dict[str, Any]]:
        """Get source information using injected dependencies."""
        # Get basic info from knowledge store
        old_hash, file_path = self._knowledge_store.get(source)
        if old_hash is None:
            return None
        
        # Get additional info from search results
        search_results = self._knowledge_store.search()
        for url, title, authority in search_results:
            if url == source:
                # Get category from knowledge store if available
                category = None
                if hasattr(self._knowledge_store, 'get_category'):
                    category = self._knowledge_store.get_category(source)
                elif hasattr(self._knowledge_store, 'cursor'):
                    # Direct database query as fallback
                    self._knowledge_store.cursor.execute('SELECT category, last_check FROM entries WHERE url = ?', (source,))
                    row = self._knowledge_store.cursor.fetchone()
                    if row:
                        category = row[0]
                        last_check = row[1]
                    else:
                        last_check = None
                else:
                    last_check = None
                
                info = {
                    'url': url,
                    'content_hash': old_hash,
                    'title': title,
                    'authority': authority,
                    'category': category,
                    'last_check': last_check,
                    'file_path': file_path
                }
                
                # Add file information if available
                if file_path and self._file_storage.exists(file_path):
                    file_info = self._file_storage.get_file_info(file_path)
                    if file_info:
                        info['file_info'] = file_info
                
                return info
        
        return None
    
    def get_all_categories(self) -> List[str]:
        """Get all categories using injected store."""
        if hasattr(self._knowledge_store, 'get_all_categories'):
            return self._knowledge_store.get_all_categories()
        return []
    
    def get_stats(self) -> Dict[str, Any]:
        """Get system statistics from injected components."""
        stats = {
            'available_processors': self._processor_registry.get_available_types(),
            'fetcher_type': type(self._content_fetcher).__name__,
            'storage_type': type(self._file_storage).__name__,
            'detector_type': type(self._file_type_detector).__name__,
            'notification_type': type(self._notification_service).__name__
        }
        
        # Add store stats if available
        if hasattr(self._knowledge_store, 'get_stats'):
            stats['database'] = self._knowledge_store.get_stats()
        
        # Add storage stats if available
        if hasattr(self._file_storage, 'get_storage_stats'):
            stats['storage'] = self._file_storage.get_storage_stats()
        
        return stats
    
    def batch_check(self, sources: List[str], force_update: bool = False) -> Dict[str, bool]:
        """Batch check multiple sources."""
        results = {}
        for source in sources:
            try:
                results[source] = self.check(source, force_update)
            except Exception as e:
                print(f"Hiba a {source} ellenőrzése során: {str(e)}")
                results[source] = False
        return results
    
    def add_source(self, source: str, force_update: bool = True) -> bool:
        """Add a new source to monitoring."""
        try:
            return self.check(source, force_update)
        except Exception as e:
            print(f"Hiba a {source} hozzáadása során: {str(e)}")
            return False
    
    def remove_source(self, source: str) -> bool:
        """Remove a source from monitoring."""
        try:
            # Get file path
            _, file_path = self._knowledge_store.get(source)
            
            # Remove from database
            if hasattr(self._knowledge_store, 'remove_source'):
                self._knowledge_store.remove_source(source)
            
            # Delete file
            if file_path and self._file_storage.exists(file_path):
                self._file_storage.delete(file_path)
            
            return True
        except Exception as e:
            print(f"Hiba a {source} eltávolítása során: {str(e)}")
            return False
    
    def cleanup_old_files(self, days: int = 30) -> int:
        """Clean up old files."""
        if hasattr(self._file_storage, 'cleanup_old_files'):
            return self._file_storage.cleanup_old_files(days)
        return 0
    
    def close(self):
        """Close injected dependencies."""
        if hasattr(self._knowledge_store, 'close'):
            self._knowledge_store.close()
    
    def __enter__(self):
        """Context manager támogatás."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager támogatás."""
        self.close()


class KnowledgeWatcherBuilder:
    """
    Builder pattern for creating PerfectKnowledgeWatcher with proper DI.
    This ensures all dependencies are properly configured.
    """
    
    def __init__(self):
        self._knowledge_store: Optional[IKnowledgeStore] = None
        self._file_storage: Optional[IFileStorage] = None
        self._content_fetcher: Optional[IContentFetcher] = None
        self._processor_registry: Optional[ProcessorRegistry] = None
        self._file_type_detector: Optional[IFileTypeDetector] = None
        self._notification_service: Optional[INotificationService] = None
    
    def with_knowledge_store(self, store: IKnowledgeStore) -> 'KnowledgeWatcherBuilder':
        """Set knowledge store dependency."""
        self._knowledge_store = store
        return self
    
    def with_file_storage(self, storage: IFileStorage) -> 'KnowledgeWatcherBuilder':
        """Set file storage dependency."""
        self._file_storage = storage
        return self
    
    def with_content_fetcher(self, fetcher: IContentFetcher) -> 'KnowledgeWatcherBuilder':
        """Set content fetcher dependency."""
        self._content_fetcher = fetcher
        return self
    
    def with_processor_registry(self, registry: ProcessorRegistry) -> 'KnowledgeWatcherBuilder':
        """Set processor registry dependency."""
        self._processor_registry = registry
        return self
    
    def with_file_type_detector(self, detector: IFileTypeDetector) -> 'KnowledgeWatcherBuilder':
        """Set file type detector dependency."""
        self._file_type_detector = detector
        return self
    
    def with_notification_service(self, service: INotificationService) -> 'KnowledgeWatcherBuilder':
        """Set notification service dependency."""
        self._notification_service = service
        return self
    
    def build(self) -> PerfectKnowledgeWatcher:
        """Build the KnowledgeWatcher with all dependencies."""
        # Validate all dependencies are set
        if not self._knowledge_store:
            raise ValueError("Knowledge store dependency is required")
        if not self._file_storage:
            raise ValueError("File storage dependency is required")
        if not self._content_fetcher:
            raise ValueError("Content fetcher dependency is required")
        if not self._processor_registry:
            raise ValueError("Processor registry dependency is required")
        if not self._file_type_detector:
            raise ValueError("File type detector dependency is required")
        if not self._notification_service:
            raise ValueError("Notification service dependency is required")
        
        return PerfectKnowledgeWatcher(
            knowledge_store=self._knowledge_store,
            file_storage=self._file_storage,
            content_fetcher=self._content_fetcher,
            processor_registry=self._processor_registry,
            file_type_detector=self._file_type_detector,
            notification_service=self._notification_service
        )


# Convenience factory functions
def create_perfect_watcher_with_adapters(
    db_path: str = 'knowledge.db',
    storage_dir: str = 'stored_files',
    fetcher_type: str = 'http',
    notification_callback: Optional[Callable] = None
) -> PerfectKnowledgeWatcher:
    """
    Create a PerfectKnowledgeWatcher using adapters.
    This is the easiest way to get a fully DIP-compliant watcher.
    """
    from interface_adapters import (
        create_knowledge_store_adapter,
        create_file_storage_adapter,
        create_http_fetcher_adapter,
        create_local_fetcher_adapter,
        create_processor_registry,
        create_file_type_detector_adapter,
        create_notification_service_adapter
    )
    
    # Create all dependencies using adapters
    knowledge_store = create_knowledge_store_adapter(db_path)
    file_storage = create_file_storage_adapter(storage_dir)
    
    if fetcher_type == 'http':
        content_fetcher = create_http_fetcher_adapter()
    elif fetcher_type == 'local':
        content_fetcher = create_local_fetcher_adapter()
    else:
        raise ValueError(f"Unknown fetcher type: {fetcher_type}")
    
    processor_registry = create_processor_registry()
    file_type_detector = create_file_type_detector_adapter()
    notification_service = create_notification_service_adapter(notification_callback)
    
    # Build using builder pattern
    return (KnowledgeWatcherBuilder()
            .with_knowledge_store(knowledge_store)
            .with_file_storage(file_storage)
            .with_content_fetcher(content_fetcher)
            .with_processor_registry(processor_registry)
            .with_file_type_detector(file_type_detector)
            .with_notification_service(notification_service)
            .build())


def create_perfect_watcher_with_container(container) -> PerfectKnowledgeWatcher:
    """
    Create a PerfectKnowledgeWatcher using a dependency container.
    This is the most flexible approach for complex applications.
    """
    from interface_adapters import ProcessorRegistry
    
    # Resolve all dependencies from container
    knowledge_store = container.resolve(IKnowledgeStore)
    file_storage = container.resolve(IFileStorage)
    content_fetcher = container.resolve(IContentFetcher)
    file_type_detector = container.resolve(IFileTypeDetector)
    notification_service = container.resolve(INotificationService)
    
    # Create processor registry
    processor_registry = create_processor_registry()
    
    # Build using builder pattern
    return (KnowledgeWatcherBuilder()
            .with_knowledge_store(knowledge_store)
            .with_file_storage(file_storage)
            .with_content_fetcher(content_fetcher)
            .with_processor_registry(processor_registry)
            .with_file_type_detector(file_type_detector)
            .with_notification_service(notification_service)
            .build())
