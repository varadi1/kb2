#!/usr/bin/env python3
"""
Offline teszt a Knowledge Base System működésének ellenőrzéséhez.
Ez a teszt nem igényel külső hálózati kapcsolatot.
"""

import os
import tempfile
from knowledge_watcher import create_perfect_watcher_with_adapters
from file_storage import FileStorage
from content_processor import HtmlProcessor, PdfProcessor

def create_test_html():
    """Létrehoz egy teszt HTML fájlt."""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Jogi Dokumentum - Teszt</title>
        <meta charset="utf-8">
    </head>
    <body>
        <h1>Magyar Törvény</h1>
        <p>Ez egy teszt törvényi rendelkezés a Knowledge Base System demonstrálásához.</p>
        <p>A rendszer automatikusan felismeri a jogi kategóriát és magas hatósági szintet rendel hozzá.</p>
        <h2>Rendelkezések</h2>
        <ul>
            <li>Első rendelkezés</li>
            <li>Második rendelkezés</li>
            <li>Harmadik rendelkezés</li>
        </ul>
    </body>
    </html>
    """


def test_local_file_processing():
    """Helyi fájl feldolgozás tesztelése."""
    print("🧪 Helyi fájl feldolgozás tesztelése...")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        # Teszt HTML fájl létrehozása
        html_content = create_test_html()
        test_file = os.path.join(temp_dir, 'test_document.html')
        
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        # KnowledgeWatcher létrehozása helyi fetcher-rel
        watcher = create_perfect_watcher_with_adapters(
            fetcher_type='local',
            db_path=os.path.join(temp_dir, 'test.db'),
            storage_dir=os.path.join(temp_dir, 'storage')
        )
        
        try:
            # Helyi fájl ellenőrzése
            print("1. Helyi HTML fájl feldolgozása...")
            changed = watcher.check(test_file)
            print(f"   ✅ Fájl feldolgozva, változás: {changed}")
            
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
            info = watcher.get_source_info(test_file)
            assert info is not None, "Forrás információk nem elérhetők"
            print(f"   ✅ Forrás cím: {info['title']}")
            print(f"   ✅ Kategória: {info['category']}")
            print(f"   ✅ Hatóság: {info['authority']}")
            
            # Kategória alapú keresés
            print("5. Kategória alapú keresés...")
            legal_results = watcher.search_knowledge(category='jogi')
            print(f"   ✅ Jogi dokumentumok: {len(legal_results)}")
            
            # Hatósági szint alapú keresés
            print("6. Hatósági szint alapú keresés...")
            high_authority_results = watcher.search_knowledge(min_authority=8)
            print(f"   ✅ Magas hatóságú dokumentumok: {len(high_authority_results)}")
            
            print("\n✅ Helyi fájl feldolgozás teszt sikeres!")
            return True
            
        except Exception as e:
            print(f"\n❌ Teszt hiba: {str(e)}")
            return False
        finally:
            watcher.close()


def test_file_storage():
    """FileStorage tesztelése."""
    print("\n📁 FileStorage tesztelése...")
    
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
        
        # Fájl törlése
        deleted = storage.delete(file_path)
        assert deleted, "Fájl törlése sikertelen"
        print("   ✅ Fájl törlés sikeres")
        
        print("✅ FileStorage teszt sikeres!")
        return True


def test_content_processor():
    """ContentProcessor tesztelése."""
    print("\n🔧 ContentProcessor tesztelése...")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        # HTML processor tesztelése
        html_processor = HtmlProcessor()
        
        # Teszt HTML tartalom létrehozása
        test_html = create_test_html()
        test_file = os.path.join(temp_dir, 'test.html')
        
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write(test_html)
        
        # HTML feldolgozás
        result = html_processor.process(test_file)
        
        assert result['title'] == 'Jogi Dokumentum - Teszt', "Cím nem megfelelő"
        assert result['category'] == 'jogi', "Kategória nem megfelelő"
        assert result['authority'] == 9, "Hatósági szint nem megfelelő"
        assert 'hash' in result, "Hash hiányzik"
        
        print(f"   ✅ Cím: {result['title']}")
        print(f"   ✅ Kategória: {result['category']}")
        print(f"   ✅ Hatóság: {result['authority']}")
        print(f"   ✅ Hash: {result['hash'][:16]}...")
        
        # Processor factory tesztelése
        from content_processor import ProcessorFactory
        processor = ProcessorFactory.auto_detect_processor(test_file)
        assert isinstance(processor, HtmlProcessor), "Auto-detection nem működik"
        print("   ✅ Auto-detection sikeres")
        
        print("✅ ContentProcessor teszt sikeres!")
        return True


def test_batch_operations():
    """Tömeges műveletek tesztelése."""
    print("\n🔄 Tömeges műveletek tesztelése...")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        # Több teszt fájl létrehozása
        test_files = []
        for i in range(3):
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head><title>Dokumentum {i+1}</title></head>
            <body>
                <h1>Dokumentum {i+1}</h1>
                <p>Ez a {i+1}. teszt dokumentum.</p>
            </body>
            </html>
            """
            test_file = os.path.join(temp_dir, f'test_{i+1}.html')
            with open(test_file, 'w', encoding='utf-8') as f:
                f.write(html_content)
            test_files.append(test_file)
        
        # KnowledgeWatcher létrehozása
        watcher = create_perfect_watcher_with_adapters(
            fetcher_type='local',
            db_path=os.path.join(temp_dir, 'test.db'),
            storage_dir=os.path.join(temp_dir, 'storage')
        )
        
        try:
            # Tömeges ellenőrzés
            print("1. Tömeges fájl feldolgozás...")
            results = watcher.batch_check(test_files)
            
            success_count = sum(1 for success in results.values() if success)
            print(f"   ✅ Sikeresen feldolgozva: {success_count}/{len(test_files)} fájl")
            
            # Statisztikák
            stats = watcher.get_stats()
            print(f"   ✅ Összes bejegyzés: {stats['database']['total_entries']}")
            
            # Kategóriák listázása
            categories = watcher.get_all_categories()
            print(f"   ✅ Kategóriák: {', '.join(categories)}")
            
            print("✅ Tömeges műveletek teszt sikeres!")
            return True
            
        except Exception as e:
            print(f"❌ Tömeges műveletek teszt hiba: {str(e)}")
            return False
        finally:
            watcher.close()


def main():
    """Főteszt futtatása."""
    print("🚀 Knowledge Base System offline tesztelése")
    print("=" * 50)
    
    tests = [
        test_local_file_processing,
        test_file_storage,
        test_content_processor,
        test_batch_operations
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
        print("🎉 Minden offline teszt sikeresen lefutott!")
        return True
    else:
        print("⚠️  Néhány teszt sikertelen volt.")
        return False


if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)

