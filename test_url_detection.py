#!/usr/bin/env python3
"""
Test script to verify URL extension detection fix.
Tests various URL formats without clear extensions.
"""

import os
import tempfile
from knowledge_watcher import create_perfect_watcher_with_adapters
from file_type_detector import FileTypeDetector


def test_file_type_detection():
    """Test the FileTypeDetector with various inputs."""
    print("🔍 FileTypeDetector tesztelése...")
    
    # Test cases: (source, content_type, content, expected_type)
    test_cases = [
        # URL with extension
        ("https://example.com/document.pdf", "application/pdf", None, "pdf"),
        ("https://example.com/page.html", "text/html", None, "html"),
        
        # URL without extension but with content-type
        ("https://example.com/document", "application/pdf", None, "pdf"),
        ("https://example.com/page", "text/html", None, "html"),
        
        # URL without extension and content-type, but with content
        ("https://example.com/unknown", None, b"%PDF-1.4", "pdf"),
        ("https://example.com/unknown", None, b"<!DOCTYPE html>", "html"),
        
        # URL analysis
        ("https://example.com/pdf/document", None, None, "pdf"),
        ("https://example.com/html/page", None, None, "html"),
        
        # Default fallback for HTTP URLs
        ("https://example.com/unknown", None, None, "html"),
    ]
    
    passed = 0
    for i, (source, content_type, content, expected) in enumerate(test_cases, 1):
        try:
            result = FileTypeDetector.detect_processor_type(
                source=source,
                content_type=content_type,
                content=content
            )
            if result == expected:
                status = "✅"
                passed += 1
            else:
                status = "❌"
            print(f"   {status} Test {i}: {source} -> {result} (expected: {expected})")
        except Exception as e:
            print(f"   ❌ Test {i}: {source} -> Error: {str(e)}")
    
    print(f"✅ FileTypeDetector teszt befejezve! ({passed}/{len(test_cases)} sikeres)")
    return passed == len(test_cases)


def test_url_without_extension():
    """Test processing URLs without clear extensions."""
    print("\n🌐 URL feldolgozás kiterjesztés nélkül...")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create test HTML content
        html_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Test Document</title>
        </head>
        <body>
            <h1>Test Document</h1>
            <p>This is a test document without file extension in URL.</p>
        </body>
        </html>
        """
        
        # Create a test file
        test_file = os.path.join(temp_dir, 'test_document')
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        # Test with local file (no extension)
        watcher = create_perfect_watcher_with_adapters(
            fetcher_type='local',
            db_path=os.path.join(temp_dir, 'test.db'),
            storage_dir=os.path.join(temp_dir, 'storage')
        )
        
        try:
            print("1. Helyi fájl feldolgozása kiterjesztés nélkül...")
            changed = watcher.check(test_file)
            print(f"   ✅ Fájl feldolgozva, változás: {changed}")
            
            # Check if it was processed correctly
            info = watcher.get_source_info(test_file)
            if info:
                print(f"   ✅ Cím: {info['title']}")
                print(f"   ✅ Kategória: {info['category']}")
                print(f"   ✅ Hatóság: {info['authority']}")
            
            print("✅ URL feldolgozás teszt sikeres!")
            return True
            
        except Exception as e:
            print(f"❌ URL feldolgozás teszt hiba: {str(e)}")
            return False
        finally:
            watcher.close()


def test_content_type_detection():
    """Test content-type based detection."""
    print("\n📋 Content-type alapú detektálás...")
    
    # Test content-type mappings
    content_types = [
        ("text/html", "html"),
        ("application/pdf", "pdf"),
        ("application/xhtml+xml", "html"),
        ("text/plain", "html"),  # Should be treated as HTML
        ("application/octet-stream", None),  # Should fail
    ]
    
    passed = 0
    for content_type, expected in content_types:
        try:
            result = FileTypeDetector.detect_from_content_type(content_type)
            if result == expected:
                status = "✅"
                passed += 1
            else:
                status = "❌"
            print(f"   {status} {content_type} -> {result} (expected: {expected})")
        except Exception as e:
            print(f"   ❌ {content_type} -> Error: {str(e)}")
    
    print(f"✅ Content-type detektálás teszt befejezve! ({passed}/{len(content_types)} sikeres)")
    return passed == len(content_types)


def test_magic_bytes_detection():
    """Test magic bytes detection."""
    print("\n🔮 Magic bytes detektálás...")
    
    # Test magic bytes
    test_cases = [
        (b"%PDF-1.4\n", "pdf"),
        (b"<!DOCTYPE html>", "html"),
        (b"<html>", "html"),
        (b"<HTML>", "html"),
        (b"Some random content", None),
    ]
    
    passed = 0
    for content, expected in test_cases:
        try:
            result = FileTypeDetector.detect_from_content(content)
            if result == expected:
                status = "✅"
                passed += 1
            else:
                status = "❌"
            print(f"   {status} {content[:20]}... -> {result} (expected: {expected})")
        except Exception as e:
            print(f"   ❌ {content[:20]}... -> Error: {str(e)}")
    
    print(f"✅ Magic bytes detektálás teszt befejezve! ({passed}/{len(test_cases)} sikeres)")
    return passed == len(test_cases)


def test_extension_detection():
    """Test file extension detection."""
    print("\n📁 Fájl kiterjesztés detektálás...")
    
    # Test extensions
    test_cases = [
        ("document.pdf", "pdf"),
        ("page.html", "html"),
        ("file.htm", "html"),
        ("text.txt", "html"),  # Should be treated as HTML
        ("unknown.xyz", None),
    ]
    
    passed = 0
    for filename, expected in test_cases:
        try:
            result = FileTypeDetector.detect_from_extension(filename)
            if result == expected:
                status = "✅"
                passed += 1
            else:
                status = "❌"
            print(f"   {status} {filename} -> {result} (expected: {expected})")
        except Exception as e:
            print(f"   ❌ {filename} -> Error: {str(e)}")
    
    print(f"✅ Fájl kiterjesztés detektálás teszt befejezve! ({passed}/{len(test_cases)} sikeres)")
    return passed == len(test_cases)


def main():
    """Főteszt futtatása."""
    print("🚀 URL Extension Detection Fix - Tesztelés")
    print("=" * 50)
    
    tests = [
        test_file_type_detection,
        test_url_without_extension,
        test_content_type_detection,
        test_magic_bytes_detection,
        test_extension_detection,
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Teszt hiba: {str(e)}")
    
    print(f"\n📊 Eredmények: {passed}/{total} teszt sikeres")
    
    if passed == total:
        print("🎉 Minden URL detektálás teszt sikeresen lefutott!")
        print("\n✅ A probléma megoldva: URL-ek kiterjesztés nélkül is feldolgozhatók!")
        return True
    else:
        print("⚠️  Néhány teszt sikertelen volt.")
        return False


if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
