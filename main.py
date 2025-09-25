#!/usr/bin/env python3
"""
Knowledge Base System - Használati példák és demonstráció

Ez a fájl bemutatja a tudásbázis rendszer használatát különböző forgatókönyvekben.
"""

import os
import sys
from typing import Dict, Any

# Importáljuk a modulokat
from knowledge_watcher import create_perfect_watcher_with_adapters
from knowledge_store import KnowledgeStore
from content_fetcher import HttpFetcher, LocalFetcher, FetcherFactory
from content_processor import HtmlProcessor, PdfProcessor, ProcessorFactory
from file_storage import FileStorage


def notification_callback(notification: Dict[str, Any]):
    """
    Példa értesítési callback függvény.
    
    Args:
        notification: Értesítési adatok
    """
    print(f"🔔 ÉRTESÍTÉS: {notification['title']} frissült!")
    print(f"   Kategória: {notification['category']}")
    print(f"   Hatóság: {notification['authority']}")
    print(f"   Időpont: {notification['timestamp']}")
    print("-" * 50)


def demo_basic_usage():
    """Alapvető használat bemutatása."""
    print("=== ALAPVETŐ HASZNÁLAT ===")
    
    # KnowledgeWatcher létrehozása értesítési callback-kel
    watcher = create_perfect_watcher_with_adapters(
        fetcher_type='http',
        notification_callback=notification_callback
    )
    
    try:
        # HTTP forrás ellenőrzése
        print("1. HTTP forrás ellenőrzése...")
        url = 'https://example.com'  # Megbízható teszt URL
        changed = watcher.check(url)
        print(f"   Változás történt: {changed}")
        
        # Helyi fájl ellenőrzése (ha létezik)
        print("\n2. Helyi fájl ellenőrzése...")
        local_file = 'example.pdf'
        if os.path.exists(local_file):
            watcher_local = create_perfect_watcher_with_adapters(fetcher_type='local')
            changed = watcher_local.check(local_file)
            print(f"   Változás történt: {changed}")
        else:
            print(f"   Fájl nem található: {local_file}")
        
        # Keresés a tudásbázisban
        print("\n3. Keresés a tudásbázisban...")
        results = watcher.search_knowledge()
        print(f"   Találatok száma: {len(results)}")
        for url, title, authority in results:
            print(f"   - {title} (hatóság: {authority})")
        
    except Exception as e:
        print(f"Hiba: {str(e)}")
    finally:
        watcher.close()


def demo_advanced_features():
    """Haladó funkciók bemutatása."""
    print("\n=== HALADÓ FUNKCIÓK ===")
    
    with create_perfect_watcher_with_adapters() as watcher:
        # Statisztikák lekérése
        print("1. Statisztikák:")
        stats = watcher.get_stats()
        print(f"   Adatbázis bejegyzések: {stats['database']['total_entries']}")
        print(f"   Kategóriák: {stats['database']['total_categories']}")
        print(f"   Tárolt fájlok: {stats['storage']['total_files']}")
        print(f"   Tárhely méret: {stats['storage']['total_size']} bájt")
        
        # Kategóriák listázása
        print("\n2. Elérhető kategóriák:")
        categories = watcher.get_all_categories()
        for category in categories:
            print(f"   - {category}")
        
        # Forrás információk lekérése
        print("\n3. Forrás információk:")
        sources = watcher.search_knowledge()
        for url, title, authority in sources[:3]:  # Első 3 eredmény
            info = watcher.get_source_info(url)
            if info:
                print(f"   {title}:")
                print(f"     Kategória: {info['category']}")
                print(f"     Utolsó ellenőrzés: {info['last_check']}")
                if 'file_info' in info:
                    print(f"     Fájl méret: {info['file_info']['size']} bájt")


def demo_batch_operations():
    """Tömeges műveletek bemutatása."""
    print("\n=== TÖMEGES MŰVELETEK ===")
    
    with create_perfect_watcher_with_adapters() as watcher:
        # Több forrás ellenőrzése egyszerre
        print("1. Tömeges ellenőrzés:")
        test_sources = [
            'https://example.com',
            'https://httpbin.org/robots.txt',  # Egyszerű szöveges tartalom
            # További források hozzáadhatók
        ]
        
        results = watcher.batch_check(test_sources)
        for source, changed in results.items():
            print(f"   {source}: {'Változás' if changed else 'Nincs változás'}")
        
        # Régi fájlok törlése
        print("\n2. Régi fájlok törlése (30 napnál régebbiek):")
        deleted_count = watcher.cleanup_old_files(days=30)
        print(f"   Törölt fájlok: {deleted_count}")


def demo_individual_components():
    """Egyedi komponensek bemutatása."""
    print("\n=== EGYEDI KOMPONENSEK ===")
    
    # FileStorage használata
    print("1. FileStorage:")
    storage = FileStorage('demo_storage')
    
    # Teszt tartalom mentése
    test_content = b"Ez egy teszt tartalom."
    file_path = storage.save('test_source', test_content)
    print(f"   Mentett fájl: {file_path}")
    
    # Fájl információk
    file_info = storage.get_file_info(file_path)
    if file_info:
        print(f"   Fájl méret: {file_info['size']} bájt")
    
    # Tárhely statisztikák
    stats = storage.get_storage_stats()
    print(f"   Tárolt fájlok: {stats['total_files']}")
    
    # Fetcher használata
    print("\n2. ContentFetcher:")
    http_fetcher = HttpFetcher()
    if http_fetcher.can_fetch('https://example.com'):
        try:
            content = http_fetcher.fetch('https://example.com')
            print(f"   Lekért tartalom mérete: {len(content)} bájt")
        except Exception as e:
            print(f"   Hiba: {str(e)}")
    
    # Processor használata
    print("\n3. ContentProcessor:")
    html_processor = HtmlProcessor()
    if html_processor.can_process(file_path):
        try:
            result = html_processor.process(file_path)
            print(f"   Feldolgozott kategória: {result['category']}")
            print(f"   Hatósági szint: {result['authority']}")
        except Exception as e:
            print(f"   Hiba: {str(e)}")


def demo_factory_patterns():
    """Factory minták bemutatása."""
    print("\n=== FACTORY MINTÁK ===")
    
    # FetcherFactory használata
    print("1. FetcherFactory:")
    http_fetcher = FetcherFactory.create_fetcher('http')
    local_fetcher = FetcherFactory.create_fetcher('local')
    
    print(f"   HTTP fetcher típus: {type(http_fetcher).__name__}")
    print(f"   Local fetcher típus: {type(local_fetcher).__name__}")
    
    # Auto-detection
    auto_fetcher = FetcherFactory.auto_detect_fetcher('https://example.com')
    print(f"   Auto-detected fetcher: {type(auto_fetcher).__name__}")
    
    # ProcessorFactory használata
    print("\n2. ProcessorFactory:")
    available_processors = ProcessorFactory.get_available_processors()
    print(f"   Elérhető processzorok: {list(available_processors.keys())}")
    
    html_processor = ProcessorFactory.create_processor('html')
    pdf_processor = ProcessorFactory.create_processor('pdf')
    
    print(f"   HTML processor típus: {type(html_processor).__name__}")
    print(f"   PDF processor típus: {type(pdf_processor).__name__}")


def main():
    """Főprogram - minden demó futtatása."""
    print("🧠 KNOWLEDGE BASE SYSTEM - DEMONSTRÁCIÓ")
    print("=" * 60)
    
    try:
        # Alapvető használat
        demo_basic_usage()
        
        # Haladó funkciók
        demo_advanced_features()
        
        # Tömeges műveletek
        demo_batch_operations()
        
        # Egyedi komponensek
        demo_individual_components()
        
        # Factory minták
        demo_factory_patterns()
        
        print("\n✅ Minden demó sikeresen lefutott!")
        
    except KeyboardInterrupt:
        print("\n⏹️  Demó megszakítva a felhasználó által.")
    except Exception as e:
        print(f"\n❌ Hiba a demó futtatása során: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()

