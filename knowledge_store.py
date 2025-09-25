import sqlite3
from datetime import datetime
from typing import Optional, List, Tuple


class KnowledgeStore:
    """
    Tudásbázis metaadatok tárolása SQLite adatbázisban.
    Kezeli a források metaadatait, kategóriákat és hatósági szinteket.
    """
    
    def __init__(self, db: str = 'knowledge.db'):
        """
        Inicializálja a KnowledgeStore-t.
        
        Args:
            db: SQLite adatbázis fájl elérési útja
        """
        self.conn = sqlite3.connect(db)
        self.cursor = self.conn.cursor()
        self._create_tables()
    
    def _create_tables(self):
        """Létrehozza a szükséges táblákat az adatbázisban."""
        self.cursor.execute('''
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
        self.conn.commit()
    
    def save(self, source: str, data: dict) -> None:
        """
        Ment egy bejegyzést az adatbázisba.
        
        Args:
            source: Forrás URL vagy elérési út
            data: Metaadatok szótára (hash, category, authority, title, file_path)
        """
        now = datetime.now().isoformat()
        self.cursor.execute('''
            INSERT OR REPLACE INTO entries (url, content_hash, category, authority, title, last_check, file_path)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (source, data['hash'], data['category'], data['authority'], data['title'], now, data['file_path']))
        self.conn.commit()
    
    def get(self, source: str) -> Tuple[Optional[str], Optional[str]]:
        """
        Lekéri egy forrás metaadatait.
        
        Args:
            source: Forrás URL vagy elérési út
            
        Returns:
            Tuple: (content_hash, file_path) vagy (None, None) ha nem található
        """
        self.cursor.execute('SELECT content_hash, file_path FROM entries WHERE url = ?', (source,))
        row = self.cursor.fetchone()
        return row if row else (None, None)
    
    def search(self, category: Optional[str] = None, min_authority: Optional[int] = None) -> List[Tuple[str, str, int]]:
        """
        Keresés a tudásbázisban.
        
        Args:
            category: Kategória szűrés (opcionális)
            min_authority: Minimális hatósági szint (opcionális)
            
        Returns:
            Lista: [(url, title, authority), ...] tuple-ok listája
        """
        sql = 'SELECT url, title, authority FROM entries WHERE 1=1'
        args = []
        
        if category:
            sql += ' AND category = ?'
            args.append(category)
        
        if min_authority is not None:
            sql += ' AND authority >= ?'
            args.append(min_authority)
        
        self.cursor.execute(sql, args)
        return self.cursor.fetchall()
    
    def get_all_categories(self) -> List[str]:
        """
        Visszaadja az összes egyedi kategóriát.
        
        Returns:
            Lista: Egyedi kategóriák listája
        """
        self.cursor.execute('SELECT DISTINCT category FROM entries WHERE category IS NOT NULL')
        return [row[0] for row in self.cursor.fetchall()]
    
    def get_stats(self) -> dict:
        """
        Visszaadja a tudásbázis statisztikáit.
        
        Returns:
            Szótár: Statisztikai adatok
        """
        self.cursor.execute('SELECT COUNT(*) FROM entries')
        total_entries = self.cursor.fetchone()[0]
        
        self.cursor.execute('SELECT COUNT(DISTINCT category) FROM entries WHERE category IS NOT NULL')
        total_categories = self.cursor.fetchone()[0]
        
        self.cursor.execute('SELECT AVG(authority) FROM entries WHERE authority IS NOT NULL')
        avg_authority = self.cursor.fetchone()[0] or 0
        
        return {
            'total_entries': total_entries,
            'total_categories': total_categories,
            'average_authority': round(avg_authority, 2)
        }
    
    def close(self):
        """Bezárja az adatbázis kapcsolatot."""
        self.conn.close()
    
    def __enter__(self):
        """Context manager támogatás."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager támogatás."""
        self.close()

