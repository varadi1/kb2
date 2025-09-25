#!/usr/bin/env python3
"""
Egyszerű példa a Knowledge Base System használatára.
Ez a script működik anélkül, hogy telepíteni kellene a külső függőségeket.
"""

import os
import tempfile
import sqlite3
from datetime import datetime


def create_sample_html():
    """Létrehoz egy minta HTML fájlt."""
    html_content = """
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
    return html_content


def demo_knowledge_store():
    """KnowledgeStore demonstrálása."""
    print("📚 KnowledgeStore demonstrálása")
    print("-" * 40)
    
    # Ideiglenes adatbázis létrehozása
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
        db_path = f.name
    
    try:
        # Adatbázis inicializálása
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Tábla létrehozása
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS entries (
                url TEXT PRIMARY KEY,
                content_hash TEXT,
                category TEXT,
                authority INTEGER,
                title TEXT,
                last_check DATETIME,
                file_path TEXT
            )
        ''')
        conn.commit()
        
        # Minta adatok beszúrása
        sample_data = {
            'hash': 'abc123def456',
            'category': 'jogi',
            'authority': 9,
            'title': 'Magyar Törvény - Teszt',
            'file_path': '/tmp/test.html'
        }
        
        now = datetime.now().isoformat()
        cursor.execute('''
            INSERT INTO entries (url, content_hash, category, authority, title, last_check, file_path)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', ('https://example.com/law.html', sample_data['hash'], sample_data['category'], 
              sample_data['authority'], sample_data['title'], now, sample_data['file_path']))
        
        conn.commit()
        
        # Adatok lekérése
        cursor.execute('SELECT url, title, category, authority FROM entries')
        results = cursor.fetchall()
        
        print("Tárolt bejegyzések:")
        for url, title, category, authority in results:
            print(f"  📄 {title}")
            print(f"     URL: {url}")
            print(f"     Kategória: {category}")
            print(f"     Hatóság: {authority}")
            print()
        
        # Keresés demonstrálása
        print("Keresés 'jogi' kategóriában:")
        cursor.execute('SELECT url, title, authority FROM entries WHERE category = ?', ('jogi',))
        search_results = cursor.fetchall()
        
        for url, title, authority in search_results:
            print(f"  ✅ {title} (hatóság: {authority})")
        
        conn.close()
        
    finally:
        # Ideiglenes fájl törlése
        os.unlink(db_path)


def demo_file_storage():
    """FileStorage demonstrálása."""
    print("\n📁 FileStorage demonstrálása")
    print("-" * 40)
    
    with tempfile.TemporaryDirectory() as temp_dir:
        # Minta HTML tartalom
        html_content = create_sample_html()
        
        # Fájl mentése
        filename = "test_document.html"
        file_path = os.path.join(temp_dir, filename)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        # Fájl információk
        file_size = os.path.getsize(file_path)
        file_modified = datetime.fromtimestamp(os.path.getmtime(file_path))
        
        print(f"Fájl mentve: {filename}")
        print(f"Méret: {file_size} bájt")
        print(f"Módosítva: {file_modified}")
        
        # Fájl olvasása
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        print(f"Tartalom hossza: {len(content)} karakter")
        print("Tartalom előnézet:")
        print(content[:200] + "..." if len(content) > 200 else content)


def demo_content_analysis():
    """Tartalom elemzés demonstrálása."""
    print("\n🔍 Tartalom elemzés demonstrálása")
    print("-" * 40)
    
    html_content = create_sample_html()
    
    # Egyszerű kategória meghatározás
    content_lower = html_content.lower()
    
    if any(keyword in content_lower for keyword in ['törvény', 'rendelkezés', 'jogi']):
        category = 'jogi'
        authority = 9
    elif any(keyword in content_lower for keyword in ['szerződés', 'megállapodás']):
        category = 'szerződés'
        authority = 7
    else:
        category = 'általános'
        authority = 5
    
    # Cím kinyerése (egyszerű regex nélkül)
    title_start = html_content.find('<title>')
    title_end = html_content.find('</title>')
    if title_start != -1 and title_end != -1:
        title = html_content[title_start + 7:title_end].strip()
    else:
        title = 'Cím nélkül'
    
    # Hash számítás (egyszerű)
    content_hash = str(hash(html_content))
    
    print(f"Cím: {title}")
    print(f"Kategória: {category}")
    print(f"Hatósági szint: {authority}")
    print(f"Hash: {content_hash[:16]}...")
    
    # Kulcsszavak keresése
    keywords = ['törvény', 'rendelkezés', 'jogi', 'szerződés', 'dokumentáció']
    found_keywords = [kw for kw in keywords if kw in content_lower]
    
    print(f"Talált kulcsszavak: {', '.join(found_keywords)}")


def demo_system_workflow():
    """Teljes rendszer munkafolyamat demonstrálása."""
    print("\n🔄 Teljes rendszer munkafolyamat")
    print("-" * 40)
    
    # 1. Forrás definiálása
    source_url = "https://example.com/legal-document.html"
    print(f"1. Forrás: {source_url}")
    
    # 2. Tartalom lekérése (szimulálva)
    print("2. Tartalom lekérése...")
    html_content = create_sample_html()
    print(f"   ✅ Lekért tartalom: {len(html_content)} karakter")
    
    # 3. Fájl mentése
    print("3. Fájl mentése...")
    with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
        f.write(html_content)
        file_path = f.name
    print(f"   ✅ Mentve: {file_path}")
    
    # 4. Tartalom feldolgozása
    print("4. Tartalom feldolgozása...")
    content_lower = html_content.lower()
    
    # Cím kinyerése
    title_start = html_content.find('<title>')
    title_end = html_content.find('</title>')
    title = html_content[title_start + 7:title_end].strip() if title_start != -1 and title_end != -1 else 'Cím nélkül'
    
    # Kategória meghatározása
    if any(kw in content_lower for kw in ['törvény', 'rendelkezés']):
        category = 'jogi'
        authority = 9
    else:
        category = 'általános'
        authority = 5
    
    # Hash számítás
    content_hash = str(hash(html_content))
    
    print(f"   ✅ Cím: {title}")
    print(f"   ✅ Kategória: {category}")
    print(f"   ✅ Hatóság: {authority}")
    print(f"   ✅ Hash: {content_hash[:16]}...")
    
    # 5. Metaadatok mentése
    print("5. Metaadatok mentése...")
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
        db_path = f.name
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS entries (
            url TEXT PRIMARY KEY,
            content_hash TEXT,
            category TEXT,
            authority INTEGER,
            title TEXT,
            last_check DATETIME,
            file_path TEXT
        )
    ''')
    
    now = datetime.now().isoformat()
    cursor.execute('''
        INSERT INTO entries (url, content_hash, category, authority, title, last_check, file_path)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (source_url, content_hash, category, authority, title, now, file_path))
    
    conn.commit()
    print("   ✅ Metaadatok mentve az adatbázisba")
    
    # 6. Eredmények megjelenítése
    print("6. Eredmények:")
    cursor.execute('SELECT * FROM entries WHERE url = ?', (source_url,))
    result = cursor.fetchone()
    
    if result:
        print(f"   📄 {result[4]}")  # title
        print(f"   🔗 {result[0]}")  # url
        print(f"   📂 {result[2]}")  # category
        print(f"   ⭐ {result[3]}")  # authority
        print(f"   🕒 {result[5]}")  # last_check
        print(f"   📁 {result[6]}")  # file_path
    
    conn.close()
    
    # Cleanup
    os.unlink(db_path)
    os.unlink(file_path)
    
    print("\n✅ Teljes munkafolyamat sikeresen lefutott!")


def main():
    """Főprogram - minden demó futtatása."""
    print("🧠 KNOWLEDGE BASE SYSTEM - EGYSZERŰ DEMONSTRÁCIÓ")
    print("=" * 60)
    print("Ez a script bemutatja a rendszer alapvető működését")
    print("külső függőségek telepítése nélkül.")
    print("=" * 60)
    
    try:
        # KnowledgeStore demonstrálása
        demo_knowledge_store()
        
        # FileStorage demonstrálása
        demo_file_storage()
        
        # Tartalom elemzés demonstrálása
        demo_content_analysis()
        
        # Teljes rendszer munkafolyamat
        demo_system_workflow()
        
        print("\n🎉 Minden demonstráció sikeresen lefutott!")
        print("\nA teljes rendszer használatához telepítsd a függőségeket:")
        print("  pip3 install -r requirements.txt")
        print("\nMajd futtasd:")
        print("  python3 main.py")
        
    except Exception as e:
        print(f"\n❌ Hiba a demonstráció során: {str(e)}")


if __name__ == '__main__':
    main()

