"""
Dependency Injection Container for the Knowledge Base System.
This module provides a complete DIP implementation with a service container.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Type, TypeVar, Callable, List
from dataclasses import dataclass
import inspect

T = TypeVar('T')


@dataclass
class ServiceDefinition:
    """Definition of a service in the container."""
    service_type: Type
    implementation: Type
    singleton: bool = True
    factory: Optional[Callable] = None
    dependencies: List[str] = None


class IDependencyContainer(ABC):
    """Interface for dependency injection container."""
    
    @abstractmethod
    def register(self, service_type: Type[T], implementation: Type[T], 
                singleton: bool = True, factory: Optional[Callable] = None) -> None:
        """Register a service in the container."""
        pass
    
    @abstractmethod
    def register_instance(self, service_type: Type[T], instance: T) -> None:
        """Register a service instance in the container."""
        pass
    
    @abstractmethod
    def resolve(self, service_type: Type[T]) -> T:
        """Resolve a service from the container."""
        pass
    
    @abstractmethod
    def is_registered(self, service_type: Type) -> bool:
        """Check if a service is registered."""
        pass


class DependencyContainer(IDependencyContainer):
    """
    Simple dependency injection container implementation.
    Supports singleton and transient lifetimes.
    """
    
    def __init__(self):
        self._services: Dict[Type, ServiceDefinition] = {}
        self._instances: Dict[Type, Any] = {}
    
    def register(self, service_type: Type[T], implementation: Type[T], 
                singleton: bool = True, factory: Optional[Callable] = None) -> None:
        """
        Register a service in the container.
        
        Args:
            service_type: The interface/abstract type
            implementation: The concrete implementation
            singleton: Whether to create singleton instances
            factory: Optional factory function for complex creation
        """
        self._services[service_type] = ServiceDefinition(
            service_type=service_type,
            implementation=implementation,
            singleton=singleton,
            factory=factory
        )
    
    def register_instance(self, service_type: Type[T], instance: T) -> None:
        """
        Register a service instance in the container.
        
        Args:
            service_type: The interface/abstract type
            instance: The instance to register
        """
        self._instances[service_type] = instance
    
    def resolve(self, service_type: Type[T]) -> T:
        """
        Resolve a service from the container.
        
        Args:
            service_type: The type to resolve
            
        Returns:
            The resolved service instance
            
        Raises:
            ValueError: If service is not registered
        """
        # Check if we have a registered instance
        if service_type in self._instances:
            return self._instances[service_type]
        
        # Check if service is registered
        if service_type not in self._services:
            raise ValueError(f"Service {service_type.__name__} is not registered")
        
        service_def = self._services[service_type]
        
        # Return existing singleton instance if available
        if service_def.singleton and service_type in self._instances:
            return self._instances[service_type]
        
        # Create new instance
        if service_def.factory:
            instance = service_def.factory()
        else:
            instance = self._create_instance(service_def.implementation)
        
        # Store singleton instance
        if service_def.singleton:
            self._instances[service_type] = instance
        
        return instance
    
    def _create_instance(self, implementation: Type[T]) -> T:
        """
        Create an instance of the implementation with dependency injection.
        
        Args:
            implementation: The concrete class to instantiate
            
        Returns:
            The created instance
        """
        # Get constructor signature
        signature = inspect.signature(implementation.__init__)
        
        # Resolve dependencies
        kwargs = {}
        for param_name, param in signature.parameters.items():
            if param_name == 'self':
                continue
            
            # Try to resolve the parameter type
            if param.annotation != inspect.Parameter.empty:
                try:
                    kwargs[param_name] = self.resolve(param.annotation)
                except ValueError:
                    # If we can't resolve, use default value
                    if param.default != inspect.Parameter.empty:
                        kwargs[param_name] = param.default
                    else:
                        raise ValueError(f"Cannot resolve dependency {param_name} for {implementation.__name__}")
        
        return implementation(**kwargs)
    
    def is_registered(self, service_type: Type) -> bool:
        """Check if a service is registered."""
        return service_type in self._services or service_type in self._instances
    
    def clear(self) -> None:
        """Clear all registered services and instances."""
        self._services.clear()
        self._instances.clear()


class ServiceLocator:
    """
    Service locator pattern implementation.
    Provides global access to the dependency container.
    """
    
    _container: Optional[IDependencyContainer] = None
    
    @classmethod
    def set_container(cls, container: IDependencyContainer) -> None:
        """Set the global container."""
        cls._container = container
    
    @classmethod
    def get_container(cls) -> IDependencyContainer:
        """Get the global container."""
        if cls._container is None:
            raise RuntimeError("No container has been set. Call set_container() first.")
        return cls._container
    
    @classmethod
    def resolve(cls, service_type: Type[T]) -> T:
        """Resolve a service from the global container."""
        return cls.get_container().resolve(service_type)


class ContainerBuilder:
    """
    Builder pattern for configuring the dependency container.
    Provides a fluent interface for service registration.
    """
    
    def __init__(self):
        self._container = DependencyContainer()
    
    def register_singleton(self, service_type: Type[T], implementation: Type[T]) -> 'ContainerBuilder':
        """Register a singleton service."""
        self._container.register(service_type, implementation, singleton=True)
        return self
    
    def register_transient(self, service_type: Type[T], implementation: Type[T]) -> 'ContainerBuilder':
        """Register a transient service."""
        self._container.register(service_type, implementation, singleton=False)
        return self
    
    def register_factory(self, service_type: Type[T], factory: Callable[[], T]) -> 'ContainerBuilder':
        """Register a service with a factory function."""
        self._container.register(service_type, None, factory=factory)
        return self
    
    def register_instance(self, service_type: Type[T], instance: T) -> 'ContainerBuilder':
        """Register a service instance."""
        self._container.register_instance(service_type, instance)
        return self
    
    def build(self) -> IDependencyContainer:
        """Build and return the configured container."""
        return self._container


# Configuration functions for different environments
def configure_production_container() -> IDependencyContainer:
    """Configure container for production environment."""
    from interfaces import (
        IKnowledgeStore, IFileStorage, IContentFetcher, 
        IContentProcessor, IFileTypeDetector, INotificationService
    )
    from knowledge_store import KnowledgeStore
    from file_storage import FileStorage
    from content_fetcher import HttpFetcher
    from content_processor import HtmlProcessor, PdfProcessor
    from file_type_detector import FileTypeDetector
    from knowledge_watcher_dip import NotificationService
    
    return (ContainerBuilder()
            .register_singleton(IKnowledgeStore, KnowledgeStore)
            .register_singleton(IFileStorage, FileStorage)
            .register_singleton(IContentFetcher, HttpFetcher)
            .register_singleton(IFileTypeDetector, FileTypeDetector)
            .register_singleton(INotificationService, NotificationService)
            .register_transient(IContentProcessor, HtmlProcessor)
            .register_transient(IContentProcessor, PdfProcessor)
            .build())


def configure_test_container() -> IDependencyContainer:
    """Configure container for testing environment."""
    from interfaces import (
        IKnowledgeStore, IFileStorage, IContentFetcher, 
        IContentProcessor, IFileTypeDetector, INotificationService
    )
    
    # Mock implementations for testing
    class MockKnowledgeStore:
        def save(self, source: str, data: dict) -> None: pass
        def get(self, source: str) -> tuple: return (None, None)
        def search(self, category: str = None, min_authority: int = None) -> list: return []
        def close(self) -> None: pass
    
    class MockFileStorage:
        def save(self, source: str, content: bytes, file_extension: str = None) -> str: return "/mock/path"
        def get(self, file_path: str) -> bytes: return b"mock content"
        def delete(self, file_path: str) -> bool: return True
        def exists(self, file_path: str) -> bool: return True
    
    class MockContentFetcher:
        def fetch(self, source: str) -> bytes: return b"mock content"
        def can_fetch(self, source: str) -> bool: return True
    
    class MockContentProcessor:
        def process(self, file_path: str) -> dict: return {"hash": "mock", "category": "test", "authority": 5, "title": "Mock"}
        def can_process(self, file_path: str) -> bool: return True
    
    class MockFileTypeDetector:
        def detect_processor_type(self, source: str, content_type: str = None, content: bytes = None) -> str: return "html"
    
    class MockNotificationService:
        def notify(self, notification: dict) -> None: pass
    
    return (ContainerBuilder()
            .register_instance(IKnowledgeStore, MockKnowledgeStore())
            .register_instance(IFileStorage, MockFileStorage())
            .register_instance(IContentFetcher, MockContentFetcher())
            .register_instance(IFileTypeDetector, MockFileTypeDetector())
            .register_instance(INotificationService, MockNotificationService())
            .register_instance(IContentProcessor, MockContentProcessor())
            .build())
