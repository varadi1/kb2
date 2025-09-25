"""
File type detection utilities for the Knowledge Base System.
Handles content-type detection and file extension inference.
"""

import os
import mimetypes
from typing import Optional, Dict, Any


class FileTypeDetector:
    """
    Utility class for detecting file types from various sources.
    """
    
    # Content-type to processor mapping
    CONTENT_TYPE_MAPPING = {
        'text/html': 'html',
        'application/xhtml+xml': 'html',
        'application/pdf': 'pdf',
        'text/plain': 'html',  # Treat plain text as HTML for processing
    }
    
    # File extension to processor mapping
    EXTENSION_MAPPING = {
        '.html': 'html',
        '.htm': 'html',
        '.pdf': 'pdf',
        '.txt': 'html',  # Treat text files as HTML
    }
    
    # Magic bytes for file type detection
    MAGIC_BYTES = {
        b'%PDF': 'pdf',
        b'<!DOCTYPE html': 'html',
        b'<html': 'html',
        b'<HTML': 'html',
    }
    
    @classmethod
    def detect_from_content_type(cls, content_type: str) -> Optional[str]:
        """
        Detects processor type from HTTP content-type header.
        
        Args:
            content_type: HTTP content-type header value
            
        Returns:
            Processor type ('html', 'pdf') or None if unknown
        """
        if not content_type:
            return None
        
        # Clean content-type (remove charset, etc.)
        clean_type = content_type.split(';')[0].strip().lower()
        
        return cls.CONTENT_TYPE_MAPPING.get(clean_type)
    
    @classmethod
    def detect_from_extension(cls, file_path: str) -> Optional[str]:
        """
        Detects processor type from file extension.
        
        Args:
            file_path: File path or URL
            
        Returns:
            Processor type ('html', 'pdf') or None if unknown
        """
        ext = os.path.splitext(file_path)[1].lower()
        return cls.EXTENSION_MAPPING.get(ext)
    
    @classmethod
    def detect_from_content(cls, content: bytes) -> Optional[str]:
        """
        Detects processor type from file content (magic bytes).
        
        Args:
            content: File content bytes
            
        Returns:
            Processor type ('html', 'pdf') or None if unknown
        """
        if not content:
            return None
        
        # Check magic bytes
        for magic, file_type in cls.MAGIC_BYTES.items():
            if content.startswith(magic):
                return file_type
        
        # Check for HTML-like content
        content_str = content[:1000].decode('utf-8', errors='ignore').lower()
        if any(tag in content_str for tag in ['<html', '<!doctype', '<head', '<body']):
            return 'html'
        
        return None
    
    @classmethod
    def detect_from_url(cls, url: str) -> Optional[str]:
        """
        Detects processor type from URL.
        
        Args:
            url: URL string
            
        Returns:
            Processor type ('html', 'pdf') or None if unknown
        """
        # Try extension first
        processor_type = cls.detect_from_extension(url)
        if processor_type:
            return processor_type
        
        # Try to guess from URL path
        url_lower = url.lower()
        if any(keyword in url_lower for keyword in ['/pdf/', '.pdf', 'pdf']):
            return 'pdf'
        elif any(keyword in url_lower for keyword in ['/html/', '.html', 'html']):
            return 'html'
        
        return None
    
    @classmethod
    def detect_processor_type(cls, 
                            source: str, 
                            content_type: Optional[str] = None, 
                            content: Optional[bytes] = None) -> str:
        """
        Detects the best processor type using multiple methods.
        
        Args:
            source: Source URL or file path
            content_type: HTTP content-type header (optional)
            content: File content bytes (optional)
            
        Returns:
            Processor type ('html' or 'pdf')
            
        Raises:
            ValueError: If no suitable processor can be determined
        """
        # Priority order: content-type > content analysis > extension > URL analysis
        
        # 1. Try content-type first (most reliable for HTTP)
        if content_type:
            processor_type = cls.detect_from_content_type(content_type)
            if processor_type:
                return processor_type
        
        # 2. Try content analysis (magic bytes)
        if content:
            processor_type = cls.detect_from_content(content)
            if processor_type:
                return processor_type
        
        # 3. Try file extension
        processor_type = cls.detect_from_extension(source)
        if processor_type:
            return processor_type
        
        # 4. Try URL analysis
        processor_type = cls.detect_from_url(source)
        if processor_type:
            return processor_type
        
        # 5. Default fallback - assume HTML for web content
        if source.startswith(('http://', 'https://')):
            return 'html'
        
        # 6. If all else fails, raise an error
        raise ValueError(f"Nem sikerült meghatározni a fájl típusát: {source}")
    
    @classmethod
    def get_file_extension_for_type(cls, processor_type: str) -> str:
        """
        Gets the appropriate file extension for a processor type.
        
        Args:
            processor_type: Processor type ('html' or 'pdf')
            
        Returns:
            File extension with dot (e.g., '.html', '.pdf')
        """
        extension_mapping = {
            'html': '.html',
            'pdf': '.pdf'
        }
        return extension_mapping.get(processor_type, '.html')
    
    @classmethod
    def is_supported_type(cls, processor_type: str) -> bool:
        """
        Checks if a processor type is supported.
        
        Args:
            processor_type: Processor type to check
            
        Returns:
            True if supported, False otherwise
        """
        return processor_type in ['html', 'pdf']
    
    @classmethod
    def get_supported_types(cls) -> list:
        """
        Gets list of supported processor types.
        
        Returns:
            List of supported processor types
        """
        return ['html', 'pdf']
