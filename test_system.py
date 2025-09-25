#!/usr/bin/env python3
"""
Egyszerű teszt a Knowledge Base System működésének ellenőrzéséhez.
"""

import os
import tempfile
from knowledge_watcher import create_perfect_watcher_with_adapters


def test_basic_functionality():
    """Alapvető funkcionalitás tesztelése."""
    print("🧪 Knowledge Base System tesztelése...")
    
    # Ideiglenes könyvtár használata
    with tempfile.TemporaryDirectory() as temp_dir:
        db_path = os.path.join(temp_dir, 'test.db')
        storage_dir = os.path.join(temp_dir, 'test_storage')
        
        # KnowledgeWatcher létrehozása
        watcher = create_perfect_watcher_with_adapters(
            fetcher_type='http',
            db_path=db_path,
            storage_dir=storage_dir
        )
        
        try:
            # Teszt URL ellenőrzése
            print("1. HTTP forrás tesztelése...")
            test_url = 'https://httpbin.org/html'
            changed = watcher.check(test_url)
            print(f"   ✅ HTTP lekérés sikeres, változás: {changed}")
            
            # Statisztikák ellenőrzése
            print("2. Statisztikák ellenőrzése...")
            stats = watcher.get_stats()
            assert stats['database']['total_entries'] > 0, "Nincs bejegyzés az adatbázisban"
            print(f"   ✅ Adatbázis bejegyzések: {stats['database']['total_entries']}")
            
            # Keresés tesztelése
            print("3. Keresés tesztelése...")
            results = watcher.search_knowledge()
            assert len(results) > 0, "Nincs találat a keresésben"
            print(f"   ✅ Találatok száma: {len(results)}")
            
            # Forrás információk lekérése
            print("4. Forrás információk lekérése...")
            info = watcher.get_source_info(test_url)
            assert info is not None, "Forrás információk nem elérhetők"
            print(f"   ✅ Forrás cím: {info['title']}")
            print(f"   ✅ Kategória: {info['category']}")
            print(f"   ✅ Hatóság: {info['authority']}")
            
            print("\n✅ Minden teszt sikeresen lefutott!")
            return True
            
        except Exception as e:
            print(f"\n❌ Teszt hiba: {str(e)}")
            return False
        finally:
            watcher.close()


def test_file_storage():
    """FileStorage tesztelése."""
    print("\n📁 FileStorage tesztelése...")
    
    from file_storage import FileStorage
    
    with tempfile.TemporaryDirectory() as temp_dir:
        storage = FileStorage(temp_dir)
        
        # Teszt tartalom mentése
        test_content = "Ez egy teszt tartalom a FileStorage teszteléséhez.".encode('utf-8')
        file_path = storage.save('test_source', test_content)
        
        # Fájl létezésének ellenőrzése
        assert storage.exists(file_path), "Fájl nem lett mentve"
        print("   ✅ Fájl mentés sikeres")
        
        # Fájl tartalom lekérése
        retrieved_content = storage.get(file_path)
        assert retrieved_content == test_content, "Fájl tartalom nem egyezik"
        print("   ✅ Fájl lekérés sikeres")
        
        # Fájl információk
        file_info = storage.get_file_info(file_path)
        assert file_info is not None, "Fájl információk nem elérhetők"
        print(f"   ✅ Fájl méret: {file_info['size']} bájt")
        
        # Statisztikák
        stats = storage.get_storage_stats()
        assert stats['total_files'] == 1, "Helytelen fájl szám"
        print(f"   ✅ Tárolt fájlok: {stats['total_files']}")
        
        print("✅ FileStorage teszt sikeres!")
        return True


def test_content_processor():
    """ContentProcessor tesztelése."""
    print("\n🔧 ContentProcessor tesztelése...")
    
    from content_processor import HtmlProcessor, ProcessorFactory
    
    # HTML processor tesztelése
    html_processor = HtmlProcessor()
    
    # Teszt HTML tartalom létrehozása
    test_html = """
    <html>
        <head><title>Teszt Dokumentum</title></head>
        <body>
            <h1>Jogi Dokumentum</h1>
            <p>Ez egy törvényi rendelkezés teszteléséhez.</p>
        </body>
    </html>
    """
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
        f.write(test_html)
        temp_file = f.name
    
    try:
        # HTML feldolgozás
        result = html_processor.process(temp_file)
        
        assert result['title'] == 'Teszt Dokumentum', "Cím nem megfelelő"
        assert result['category'] == 'jogi', "Kategória nem megfelelő"
        assert result['authority'] == 9, "Hatósági szint nem megfelelő"
        assert 'hash' in result, "Hash hiányzik"
        
        print(f"   ✅ Cím: {result['title']}")
        print(f"   ✅ Kategória: {result['category']}")
        print(f"   ✅ Hatóság: {result['authority']}")
        print(f"   ✅ Hash: {result['hash'][:16]}...")
        
        # Processor factory tesztelése
        processor = ProcessorFactory.auto_detect_processor(temp_file)
        assert isinstance(processor, HtmlProcessor), "Auto-detection nem működik"
        print("   ✅ Auto-detection sikeres")
        
        print("✅ ContentProcessor teszt sikeres!")
        return True
        
    finally:
        os.unlink(temp_file)


def main():
    """Főteszt futtatása."""
    print("🚀 Knowledge Base System teljes tesztelése")
    print("=" * 50)
    
    tests = [
        test_basic_functionality,
        test_file_storage,
        test_content_processor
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
        print("🎉 Minden teszt sikeresen lefutott!")
        return True
    else:
        print("⚠️  Néhány teszt sikertelen volt.")
        return False


if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
