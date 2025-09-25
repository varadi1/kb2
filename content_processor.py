import hashlib
import io
import os
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from bs4 import BeautifulSoup
import PyPDF2


class ContentProcessor(ABC):
    """
    Absztrakt bázis osztály tartalom feldolgozáshoz.
    Definiálja a process metódus interfészét.
    """
    
    @abstractmethod
    def process(self, file_path: str) -> Dict[str, Any]:
        """
        Feldolgozza a megadott fájlt és visszaadja a metaadatokat.
        
        Args:
            file_path: Feldolgozandó fájl elérési útja
            
        Returns:
            Szótár metaadatokkal: {hash, category, authority, title}
            
        Raises:
            NotImplementedError: Ha az implementáció hiányzik
        """
        pass
    
    def can_process(self, file_path: str) -> bool:
        """
        Ellenőrzi, hogy a processor képes-e feldolgozni a megadott fájlt.
        
        Args:
            file_path: Fájl elérési útja
            
        Returns:
            True ha képes feldolgozni, False egyébként
        """
        return False
    
    def _calculate_hash(self, content: str) -> str:
        """
        Kiszámítja a tartalom MD5 hash értékét.
        
        Args:
            content: Feldolgozandó tartalom
            
        Returns:
            MD5 hash hexadecimális formátumban
        """
        return hashlib.md5(content.encode('utf-8')).hexdigest()
    
    def _extract_text_from_file(self, file_path: str) -> str:
        """
        Kinyeri a szöveget a fájlból.
        
        Args:
            file_path: Fájl elérési útja
            
        Returns:
            Kinyert szöveg
            
        Raises:
            IOError: Ha a fájl olvasása sikertelen
        """
        try:
            with open(file_path, 'rb') as f:
                return self._extract_text_from_content(f.read())
        except IOError as e:
            raise IOError(f"Fájl olvasása sikertelen: {file_path} - {str(e)}")
    
    def _extract_text_from_content(self, content: bytes) -> str:
        """
        Kinyeri a szöveget a bytes tartalomból.
        
        Args:
            content: Bytes tartalom
            
        Returns:
            Kinyert szöveg
            
        Raises:
            NotImplementedError: Ha az implementáció hiányzik
        """
        raise NotImplementedError("Az _extract_text_from_content metódus implementálása szükséges")


class HtmlProcessor(ContentProcessor):
    """
    HTML fájlok feldolgozása.
    """
    
    def __init__(self, encoding: str = 'utf-8'):
        """
        Inicializálja a HtmlProcessor-t.
        
        Args:
            encoding: Fájl kódolása
        """
        self.encoding = encoding
    
    def process(self, file_path: str) -> Dict[str, Any]:
        """
        Feldolgozza a HTML fájlt.
        
        Args:
            file_path: HTML fájl elérési útja
            
        Returns:
            Szótár metaadatokkal: {hash, category, authority, title}
        """
        text = self._extract_text_from_file(file_path)
        hash_value = self._calculate_hash(text)
        
        # HTML elemek kinyerése
        with open(file_path, 'rb') as f:
            soup = BeautifulSoup(f.read(), 'html.parser')
        
        title = self._extract_title(soup)
        category = self._determine_category(text)
        authority = self._determine_authority(text)
        
        return {
            'hash': hash_value,
            'category': category,
            'authority': authority,
            'title': title
        }
    
    def can_process(self, file_path: str) -> bool:
        """
        Ellenőrzi, hogy a fájl HTML-e.
        
        Args:
            file_path: Fájl elérési útja
            
        Returns:
            True ha HTML fájl, False egyébként
        """
        if not os.path.exists(file_path):
            return False
        
        ext = os.path.splitext(file_path)[1].lower()
        return ext in ['.html', '.htm']
    
    def _extract_text_from_content(self, content: bytes) -> str:
        """
        Kinyeri a szöveget HTML bytes tartalomból.
        
        Args:
            content: HTML bytes tartalom
            
        Returns:
            Kinyert szöveg
        """
        soup = BeautifulSoup(content, 'html.parser')
        return soup.get_text()
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """
        Kinyeri a címet a HTML-ből.
        
        Args:
            soup: BeautifulSoup objektum
            
        Returns:
            Cím vagy 'Cím nélkül'
        """
        title_tag = soup.find('title')
        if title_tag and title_tag.string:
            return title_tag.string.strip()
        
        # Próbáljuk meg h1 tag-ből
        h1_tag = soup.find('h1')
        if h1_tag and h1_tag.get_text():
            return h1_tag.get_text().strip()
        
        return 'Cím nélkül'
    
    def _determine_category(self, text: str) -> str:
        """
        Meghatározza a kategóriát a szöveg alapján.
        
        Args:
            text: Feldolgozandó szöveg
            
        Returns:
            Kategória neve
        """
        text_lower = text.lower()
        
        if any(keyword in text_lower for keyword in ['törvény', 'rendelkezés', 'jogszabály']):
            return 'jogi'
        elif any(keyword in text_lower for keyword in ['szerződés', 'megállapodás']):
            return 'szerződés'
        elif any(keyword in text_lower for keyword in ['dokumentáció', 'leírás', 'útmutató']):
            return 'dokumentáció'
        else:
            return 'általános'
    
    def _determine_authority(self, text: str) -> int:
        """
        Meghatározza a hatósági szintet a szöveg alapján.
        
        Args:
            text: Feldolgozandó szöveg
            
        Returns:
            Hatósági szint (1-10)
        """
        text_lower = text.lower()
        
        if any(keyword in text_lower for keyword in ['rendelkezés', 'törvény']):
            return 9
        elif any(keyword in text_lower for keyword in ['hivatalos', 'hatóság']):
            return 8
        elif any(keyword in text_lower for keyword in ['szerződés', 'aláírt']):
            return 7
        else:
            return 5


class PdfProcessor(ContentProcessor):
    """
    PDF fájlok feldolgozása.
    """
    
    def process(self, file_path: str) -> Dict[str, Any]:
        """
        Feldolgozza a PDF fájlt.
        
        Args:
            file_path: PDF fájl elérési útja
            
        Returns:
            Szótár metaadatokkal: {hash, category, authority, title}
        """
        text = self._extract_text_from_file(file_path)
        hash_value = self._calculate_hash(text)
        
        title = self._extract_title(file_path, text)
        category = self._determine_category(text)
        authority = self._determine_authority(text)
        
        return {
            'hash': hash_value,
            'category': category,
            'authority': authority,
            'title': title
        }
    
    def can_process(self, file_path: str) -> bool:
        """
        Ellenőrzi, hogy a fájl PDF-e.
        
        Args:
            file_path: Fájl elérési útja
            
        Returns:
            True ha PDF fájl, False egyébként
        """
        if not os.path.exists(file_path):
            return False
        
        ext = os.path.splitext(file_path)[1].lower()
        return ext == '.pdf'
    
    def _extract_text_from_content(self, content: bytes) -> str:
        """
        Kinyeri a szöveget PDF bytes tartalomból.
        
        Args:
            content: PDF bytes tartalom
            
        Returns:
            Kinyert szöveg
        """
        try:
            reader = PyPDF2.PdfReader(io.BytesIO(content))
            text = ''
            
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + '\n'
            
            return text.strip()
        except Exception as e:
            raise IOError(f"PDF feldolgozás sikertelen: {str(e)}")
    
    def _extract_title(self, file_path: str, text: str) -> str:
        """
        Kinyeri a címet a PDF-ből.
        
        Args:
            file_path: PDF fájl elérési útja
            text: Kinyert szöveg
            
        Returns:
            Cím vagy fájlnév
        """
        # Próbáljuk meg a PDF metadata-ból
        try:
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                if reader.metadata and reader.metadata.title:
                    return reader.metadata.title.strip()
        except Exception:
            pass
        
        # Próbáljuk meg a szöveg első sorából
        lines = text.split('\n')
        for line in lines[:5]:  # Első 5 sor
            line = line.strip()
            if line and len(line) > 3 and len(line) < 100:
                return line
        
        # Fájlnév használata
        filename = os.path.splitext(os.path.basename(file_path))[0]
        return filename or 'PDF Dokumentum'
    
    def _determine_category(self, text: str) -> str:
        """
        Meghatározza a kategóriát a szöveg alapján.
        
        Args:
            text: Feldolgozandó szöveg
            
        Returns:
            Kategória neve
        """
        text_lower = text.lower()
        
        if any(keyword in text_lower for keyword in ['szerződés', 'megállapodás', 'contract']):
            return 'szerződés'
        elif any(keyword in text_lower for keyword in ['törvény', 'rendelkezés', 'jogszabály']):
            return 'jogi'
        elif any(keyword in text_lower for keyword in ['dokumentáció', 'leírás', 'útmutató']):
            return 'dokumentáció'
        elif any(keyword in text_lower for keyword in ['jelentés', 'report', 'riport']):
            return 'jelentés'
        else:
            return 'dokumentum'
    
    def _determine_authority(self, text: str) -> int:
        """
        Meghatározza a hatósági szintet a szöveg alapján.
        
        Args:
            text: Feldolgozandó szöveg
            
        Returns:
            Hatósági szint (1-10)
        """
        text_lower = text.lower()
        
        if any(keyword in text_lower for keyword in ['aláírt', 'signed', 'hivatalos']):
            return 8
        elif any(keyword in text_lower for keyword in ['szerződés', 'contract', 'megállapodás']):
            return 7
        elif any(keyword in text_lower for keyword in ['jelentés', 'report', 'dokumentáció']):
            return 6
        else:
            return 5


class ProcessorFactory:
    """
    Factory osztály ContentProcessor példányok létrehozásához.
    """
    
    @staticmethod
    def create_processor(processor_type: str, **kwargs) -> ContentProcessor:
        """
        Létrehoz egy ContentProcessor példányt a megadott típus alapján.
        
        Args:
            processor_type: Processor típus ('html' vagy 'pdf')
            **kwargs: További paraméterek a processor-hoz
            
        Returns:
            ContentProcessor példány
            
        Raises:
            ValueError: Ha ismeretlen processor típus
        """
        if processor_type.lower() == 'html':
            return HtmlProcessor(**kwargs)
        elif processor_type.lower() == 'pdf':
            return PdfProcessor(**kwargs)
        else:
            raise ValueError(f"Ismeretlen processor típus: {processor_type}")
    
    @staticmethod
    def auto_detect_processor(file_path: str, **kwargs) -> ContentProcessor:
        """
        Automatikusan detektálja és létrehoz a megfelelő processor-t.
        
        Args:
            file_path: Fájl elérési útja
            **kwargs: További paraméterek
            
        Returns:
            Megfelelő ContentProcessor példány
            
        Raises:
            ValueError: Ha nem található megfelelő processor
        """
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext in ['.html', '.htm']:
            return HtmlProcessor(**kwargs)
        elif ext == '.pdf':
            return PdfProcessor(**kwargs)
        else:
            raise ValueError(f"Nincs feldolgozó .{ext} fájlokhoz")
    
    @staticmethod
    def get_available_processors() -> Dict[str, ContentProcessor]:
        """
        Visszaadja az összes elérhető processor-t.
        
        Returns:
            Szótár: {típus: processor_példány}
        """
        return {
            'html': HtmlProcessor(),
            'pdf': PdfProcessor()
        }

