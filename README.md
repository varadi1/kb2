# Knowledge Base System

A Knowledge Base System egy moduláris Python rendszer, amely automatikusan figyeli, letölti és feldolgozza különböző forrásokból származó tartalmakat. A rendszer SQLite adatbázisban tárolja a metaadatokat és helyi fájlrendszerben a letöltött tartalmakat.

## Főbb funkciók

- **Automatikus tartalom lekérés**: HTTP/HTTPS URL-ekből és helyi fájlokból
- **Intelligens fájl típus detektálás**: Content-type, magic bytes és URL elemzés alapján
- **Tartalom feldolgozás**: HTML és PDF fájlok automatikus feldolgozása
- **Metaadat kezelés**: Kategóriák, hatósági szintek és címek automatikus meghatározása
- **Változás figyelés**: Hash alapú változás detektálás
- **Értesítések**: Callback alapú értesítési rendszer
- **Keresés és szűrés**: Kategória és hatósági szint alapú keresés
- **Tömeges műveletek**: Több forrás egyidejű kezelése

## Modulok

### 1. KnowledgeStore (`knowledge_store.py`)
- SQLite adatbázis kezelés
- Metaadatok tárolása és lekérése
- Keresés és szűrés funkciók
- Statisztikák generálása

### 2. ContentFetcher (`content_fetcher.py`)
- Absztrakt bázis osztály tartalom lekéréséhez
- `HttpFetcher`: HTTP/HTTPS forrásokból való lekérés
- `LocalFetcher`: Helyi fájlokból való lekérés
- `FetcherFactory`: Automatikus fetcher detektálás

### 3. ContentProcessor (`content_processor.py`)
- Absztrakt bázis osztály tartalom feldolgozáshoz
- `HtmlProcessor`: HTML fájlok feldolgozása
- `PdfProcessor`: PDF fájlok feldolgozása
- `ProcessorFactory`: Automatikus processor detektálás

### 4. FileStorage (`file_storage.py`)
- Helyi fájlrendszer kezelés
- Fájlok mentése, törlése és lekérése
- Tárhely statisztikák
- Régi fájlok automatikus törlése

### 5. KnowledgeWatcher (`knowledge_watcher.py`)
- Fő koordinátor osztály
- Összehangolja az összes komponenst
- Változás figyelés és értesítések
- Tömeges műveletek kezelése

### 6. FileTypeDetector (`file_type_detector.py`)
- Intelligens fájl típus detektálás
- Content-type header elemzése
- Magic bytes alapú detektálás
- URL path elemzése
- Fallback mechanizmus

## Telepítés

1. **Függőségek telepítése:**
```bash
pip install -r requirements.txt
```

2. **Alapvető függőségek:**
- `requests` - HTTP kérések
- `beautifulsoup4` - HTML feldolgozás
- `PyPDF2` - PDF feldolgozás

## Használat

### Alapvető használat

```python
from knowledge_watcher import create_perfect_watcher_with_adapters

# KnowledgeWatcher létrehozása
watcher = create_perfect_watcher_with_adapters(fetcher_type='http')

# Forrás ellenőrzése
changed = watcher.check('https://example.com/document.html')
print(f"Változás történt: {changed}")

# Keresés a tudásbázisban
results = watcher.search_knowledge(category='jogi', min_authority=8)
for url, title, authority in results:
    print(f"{title} (hatóság: {authority})")

watcher.close()
```

### Értesítések használata

```python
def notification_callback(notification):
    print(f"Értesítés: {notification['title']} frissült!")

watcher = create_perfect_watcher_with_adapters(notification_callback=notification_callback)
watcher.check('https://example.com/document.html')
```

### Tömeges műveletek

```python
sources = [
    'https://example.com/doc1.html',
    'https://example.com/doc2.pdf',
    'local_file.pdf'
]

results = watcher.batch_check(sources)
for source, changed in results.items():
    print(f"{source}: {'Változás' if changed else 'Nincs változás'}")
```

### Context manager használat

```python
with create_perfect_watcher_with_adapters() as watcher:
    watcher.check('https://example.com/document.html')
    stats = watcher.get_stats()
    print(f"Összes bejegyzés: {stats['database']['total_entries']}")
```

## Konfiguráció

### KnowledgeWatcher paraméterek

- `fetcher_type`: 'http', 'local' vagy 'auto'
- `db_path`: SQLite adatbázis elérési útja
- `storage_dir`: Tároló könyvtár elérési útja
- `notification_callback`: Értesítési callback függvény

### Fetcher konfiguráció

```python
# HTTP fetcher egyedi beállításokkal
http_fetcher = HttpFetcher(
    timeout=60,
    headers={'User-Agent': 'Custom-Agent/1.0'}
)

# Local fetcher alap könyvtárral
local_fetcher = LocalFetcher(base_path='/path/to/documents')
```

## Kategóriák és hatósági szintek

### Automatikus kategória meghatározás

- **jogi**: 'törvény', 'rendelkezés', 'jogszabály' kulcsszavak
- **szerződés**: 'szerződés', 'megállapodás' kulcsszavak
- **dokumentáció**: 'dokumentáció', 'leírás', 'útmutató' kulcsszavak
- **általános**: egyéb tartalmak

### Hatósági szintek (1-10)

- **9**: Törvények, rendelkezések
- **8**: Hivatalos dokumentumok, aláírt dokumentumok
- **7**: Szerződések
- **6**: Jelentések, dokumentáció
- **5**: Általános tartalmak

## Fájlformátumok

### Támogatott formátumok

- **HTML**: `.html`, `.htm`
- **PDF**: `.pdf`

### Intelligens fájl típus detektálás

A rendszer automatikusan detektálja a fájl típust a következő módszerekkel:

1. **Content-type header**: HTTP válaszokból
2. **Magic bytes**: Fájl tartalom elejének elemzése
3. **Fájl kiterjesztés**: URL-ből vagy fájlnévből
4. **URL path elemzés**: URL útvonal kulcsszavainak keresése
5. **Fallback**: Alapértelmezett HTML processor

**Példa URL-ek kiterjesztés nélkül:**
```python
# Ezek mind működnek most:
watcher.check("https://example.com/document")  # PDF content-type alapján
watcher.check("https://example.com/page")      # HTML content-type alapján
watcher.check("https://example.com/api/data")  # Fallback HTML
```

### Új formátumok hozzáadása

1. Hozz létre egy új processor osztályt a `ContentProcessor`-ból származtatva
2. Implementáld a `process()` és `can_process()` metódusokat
3. Add hozzá a `ProcessorFactory`-hez
4. Frissítsd a `FileTypeDetector`-t az új típus támogatásához

## Hibakezelés

A rendszer robusztus hibakezeléssel rendelkezik:

- **Hálózati hibák**: Timeout és újrapróbálkozás
- **Fájl hibák**: Ellenőrzött fájl műveletek
- **Feldolgozási hibák**: Graceful fallback
- **Adatbázis hibák**: Transaction kezelés

## Teljesítmény

### Optimalizálási lehetőségek

- **Párhuzamos feldolgozás**: Több forrás egyidejű kezelése
- **Cache használat**: Redis integráció
- **Fájl tömörítés**: Automatikus tömörítés
- **Régi fájlok törlése**: Automatikus cleanup

## Fejlesztés

### Tesztelés

```bash
# Unit tesztek futtatása
pytest

# Lefedettség ellenőrzése
pytest --cov=.

# Kód formázás
black .

# Linting
flake8 .
```

### Új funkciók hozzáadása

1. **Új fetcher típus**: Származtasd a `ContentFetcher`-ből
2. **Új processor**: Származtasd a `ContentProcessor`-ból
3. **Új storage backend**: Implementáld a `FileStorage` interfészt

## Licenc

MIT License

## Közreműködés

1. Fork a repository-t
2. Hozz létre egy feature branch-et
3. Commit a változásokat
4. Push a branch-re
5. Nyiss egy Pull Request-et

## Támogatás

Ha problémába ütközöl vagy kérdésed van, nyiss egy Issue-t a GitHub repository-ban.
