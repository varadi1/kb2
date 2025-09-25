#!/bin/bash

# Knowledge Base System telepítési script

echo "🧠 Knowledge Base System telepítése..."
echo "=================================="

# Python verzió ellenőrzése
echo "Python verzió ellenőrzése..."
python3 --version

# Pip telepítése ha szükséges
echo "Pip ellenőrzése..."
if ! command -v pip3 &> /dev/null; then
    echo "Pip telepítése..."
    python3 -m ensurepip --upgrade
fi

# Függőségek telepítése
echo "Függőségek telepítése..."
pip3 install -r requirements.txt

# Könyvtárak létrehozása
echo "Könyvtárak létrehozása..."
mkdir -p stored_files
mkdir -p logs

# Teszt futtatása
echo "Teszt futtatása..."
python3 test_system.py

echo "✅ Telepítés befejezve!"
echo ""
echo "Használat:"
echo "  python3 main.py          # Demonstráció futtatása"
echo "  python3 test_system.py   # Tesztek futtatása"
echo ""
echo "Dokumentáció: README.md"

