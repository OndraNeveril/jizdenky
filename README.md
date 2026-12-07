# Jízdenky

## Anotace

Projekt, jehož cílem je vytvoření jednoduché mobilní aplikace, do které si uživatel může přidávat jednotlivé jízdenky napříč systémy a dopravci a udržovat si tak přehled o svých cestách a dlouhodobých jízdenkách.

Další plánovanou funkcí je minimalistický vyhledávač spojení pracující offline na bázi uživatelem nahraných jízdních řádů vybraných linek. Ten je nyní na samém počátku vývoje.

## Funkce

* Přidání jízdenky
* Upravení/smazání jízdenky
* Zobrazení jízdního dokladu
* Typy jízdenek:
    * Jednorázové (odkud, kam, čas, datum, místenka)
    * Dlouhodobé (od, do, kde platí)
* Zobrazení a editování jízdenek v kalendáři
* Vyhledání jízdenek podle data/místa

## Soubory

* android\_app - obsahuje soubory upravené pro fungování na androidu, struktura souborů je stejná jako v kmenové složce
    * buildozer.spec - specifikace sestavení výsledné binárky
* attachments - složka s uloženými soubory (jízdní doklady)
* data - složka s databázemi jízdenek a jízdních řádů
* database\_jizdenky.py - funkce pro kumunikaci s databází uložených jízdenek
* database\_vyhledavac.py - komunikace s databází jízdních řádů
* funkce\_vyhledavac.py - funkce pro práci s jízdními řády
* gui\_jizdenky.py - funkce definující chování a vzhled části aplikace pro práci s jízdenkami
* gui\_vyhledavac.py - funkce definující vzhled vyhledávače spojení
* main.py - samotná aplikace - má dvě oddělená rozhraní pro ukládání jízdenek a vyhledávání spojů
