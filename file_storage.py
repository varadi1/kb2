import hashlib
import os
import shutil
from typing import Optional, List, Tuple
from datetime import datetime


class FileStorage:
    """
    Letöltött tartalom mentése és kezelése a helyi fájlrendszerben.
    """
    
    def __init__(self, base_dir: str = 'stored_files'):
        """
        Inicializálja a FileStorage-t.
        
        Args:
            base_dir: Alap könyvtár a fájlok tárolásához
        """
        self.base_dir = base_dir
        self._ensure_base_dir()
    
    def _ensure_base_dir(self):
        """Biztosítja, hogy az alap könyvtár létezzen."""
        if not os.path.exists(self.base_dir):
            os.makedirs(self.base_dir)
    
    def save(self, source: str, content: bytes, file_extension: Optional[str] = None) -> str:
        """
        Ment egy tartalmat fájlba.
        
        Args:
            source: Forrás URL vagy elérési út
            content: Mentendő tartalom bytes formátumban
            file_extension: Fájl kiterjesztés (opcionális, ha nincs megadva, automatikusan meghatározza)
            
        Returns:
            A mentett fájl teljes elérési útja
        """
        filename = self._generate_filename(source, file_extension)
        file_path = os.path.join(self.base_dir, filename)
        
        try:
            with open(file_path, 'wb') as f:
                f.write(content)
            return file_path
        except IOError as e:
            raise IOError(f"Fájl mentése sikertelen: {file_path} - {str(e)}")
    
    def get(self, file_path: str) -> Optional[bytes]:
        """
        Lekéri egy fájl tartalmát.
        
        Args:
            file_path: Fájl elérési útja
            
        Returns:
            Fájl tartalma bytes formátumban vagy None ha nem található
        """
        if not os.path.exists(file_path):
            return None
        
        try:
            with open(file_path, 'rb') as f:
                return f.read()
        except IOError:
            return None
    
    def delete(self, file_path: str) -> bool:
        """
        Töröl egy fájlt.
        
        Args:
            file_path: Törlendő fájl elérési útja
            
        Returns:
            True ha sikeresen törölve, False egyébként
        """
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except IOError:
            return False
    
    def exists(self, file_path: str) -> bool:
        """
        Ellenőrzi, hogy egy fájl létezik-e.
        
        Args:
            file_path: Fájl elérési útja
            
        Returns:
            True ha létezik, False egyébként
        """
        return os.path.exists(file_path) and os.path.isfile(file_path)
    
    def get_file_info(self, file_path: str) -> Optional[dict]:
        """
        Lekéri egy fájl információit.
        
        Args:
            file_path: Fájl elérési útja
            
        Returns:
            Szótár fájl információkkal vagy None ha nem található
        """
        if not self.exists(file_path):
            return None
        
        try:
            stat = os.stat(file_path)
            return {
                'size': stat.st_size,
                'created': datetime.fromtimestamp(stat.st_ctime).isoformat(),
                'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                'path': file_path
            }
        except OSError:
            return None
    
    def list_files(self, pattern: Optional[str] = None) -> List[str]:
        """
        Listázza a tárolt fájlokat.
        
        Args:
            pattern: Fájl név minta (opcionális)
            
        Returns:
            Fájl elérési utak listája
        """
        if not os.path.exists(self.base_dir):
            return []
        
        files = []
        for filename in os.listdir(self.base_dir):
            file_path = os.path.join(self.base_dir, filename)
            if os.path.isfile(file_path):
                if pattern is None or pattern in filename:
                    files.append(file_path)
        
        return sorted(files)
    
    def cleanup_old_files(self, days: int = 30) -> int:
        """
        Törli a régi fájlokat.
        
        Args:
            days: Hány napnál régebbi fájlokat töröljön
            
        Returns:
            Törölt fájlok száma
        """
        if not os.path.exists(self.base_dir):
            return 0
        
        cutoff_time = datetime.now().timestamp() - (days * 24 * 60 * 60)
        deleted_count = 0
        
        for filename in os.listdir(self.base_dir):
            file_path = os.path.join(self.base_dir, filename)
            if os.path.isfile(file_path):
                try:
                    if os.path.getmtime(file_path) < cutoff_time:
                        os.remove(file_path)
                        deleted_count += 1
                except OSError:
                    continue
        
        return deleted_count
    
    def get_storage_stats(self) -> dict:
        """
        Visszaadja a tárhely statisztikáit.
        
        Returns:
            Szótár statisztikai adatokkal
        """
        if not os.path.exists(self.base_dir):
            return {
                'total_files': 0,
                'total_size': 0,
                'oldest_file': None,
                'newest_file': None
            }
        
        files = []
        total_size = 0
        
        for filename in os.listdir(self.base_dir):
            file_path = os.path.join(self.base_dir, filename)
            if os.path.isfile(file_path):
                try:
                    stat = os.stat(file_path)
                    files.append({
                        'path': file_path,
                        'size': stat.st_size,
                        'modified': stat.st_mtime
                    })
                    total_size += stat.st_size
                except OSError:
                    continue
        
        if not files:
            return {
                'total_files': 0,
                'total_size': 0,
                'oldest_file': None,
                'newest_file': None
            }
        
        files.sort(key=lambda x: x['modified'])
        
        return {
            'total_files': len(files),
            'total_size': total_size,
            'oldest_file': files[0]['path'],
            'newest_file': files[-1]['path']
        }
    
    def _generate_filename(self, source: str, file_extension: Optional[str] = None) -> str:
        """
        Generál egy egyedi fájlnevet a forrás alapján.
        
        Args:
            source: Forrás URL vagy elérési út
            file_extension: Fájl kiterjesztés (opcionális)
            
        Returns:
            Generált fájlnév
        """
        # Hash a forrásból
        source_hash = hashlib.md5(source.encode()).hexdigest()
        
        # Fájl kiterjesztés meghatározása
        if file_extension:
            ext = file_extension
        elif '.' in source:
            ext = os.path.splitext(source)[1][:4]  # Max 4 karakter
        else:
            ext = '.bin'  # Alapértelmezett kiterjesztés
        
        return f"{source_hash}{ext}"
    
    def copy_file(self, source_path: str, dest_path: str) -> bool:
        """
        Másol egy fájlt.
        
        Args:
            source_path: Forrás fájl elérési útja
            dest_path: Cél fájl elérési útja
            
        Returns:
            True ha sikeres, False egyébként
        """
        try:
            shutil.copy2(source_path, dest_path)
            return True
        except (IOError, OSError):
            return False
    
    def move_file(self, source_path: str, dest_path: str) -> bool:
        """
        Áthelyez egy fájlt.
        
        Args:
            source_path: Forrás fájl elérési útja
            dest_path: Cél fájl elérési útja
            
        Returns:
            True ha sikeres, False egyébként
        """
        try:
            shutil.move(source_path, dest_path)
            return True
        except (IOError, OSError):
            return False
    
    def get_available_space(self) -> Optional[int]:
        """
        Visszaadja a rendelkezésre álló tárhelyet bájtokban.
        
        Returns:
            Rendelkezésre álló tárhely bájtokban vagy None ha nem meghatározható
        """
        try:
            stat = os.statvfs(self.base_dir)
            return stat.f_bavail * stat.f_frsize
        except OSError:
            return None

