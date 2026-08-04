# Húsz feladattípus-ötlet, kategóriánként

Ez az **ötlettár** — még nincs elfogadva egyik sem. Az elfogadott és
kidolgozott típusok a [uj-feladattipusok.md](uj-feladattipusok.md) fájlban
vannak.

A hat pálya-kategória (Városi · Történelmi · Kaland · Családi · Céges ·
Horror) külön-külön kapott ötletelést, mert egészen mást kívánnak: egy családi
pályán ugyanannak a feladatnak működnie kell egy nyolcévesnek és egy
negyvenévesnek, egy céges pályán pedig olyanoknak, akik nem maguktól jöttek.

---

## Amit a kódból lemértünk, és ami a döntéseket vezette

Ezek nem feltételezések — mindegyik ellenőrizve:

| Tény | Következmény |
|---|---|
| A `time_limit_s` csak íródik, a lejátszó **soha nem olvassa** | **Ma nincs futó óra a játékosnál.** Ahol időzár kell, saját órát kell építeni |
| Polling: 4 mp előtérben, **15 mp háttérbe tett lapon**, hibánál 30 mp | „Egyszerre felfedés" nem ígérhető; zsebben lévő telefon 15 mp-et késik |
| A lánc-tábla a társak **nyers válaszát azonnal kirajzolja** | Minden titkos-tipp típushoz **új, visszatartó szerver-RPC kell** |
| Részpontozás nincs — a `partial` csak az előnézetet írja | Minden feladat mindent-vagy-semmit |
| GPS: egyetlen `getCurrentPosition`, szerveroldali bírálat | Folyamatos méterszámhoz `watchPosition` kell (kereten belül) |
| Szerepenként eltérő képernyő **már létezik** (`claim_role`) | Több ötlet nem új típus, hanem konfigréteg |

---

## VÁROSI

**1. Memória** — A csapat 45 mp-ig csak nézi a felületet, aztán hátat fordítva
mond be 2–3 megnevezhető részletet. *„Utólagos" módban a kérdés arról szól,
ami mögöttük maradt, és tilos hátrafordulni.* Derű, rácsodálkozás. A válasz
ellenőrzött, a nem-leskelődés bizalmi. **Közepes.**

**2. Jóslás** — Tippelnek valamire, amit innen nem látnak, de a hely
logikájából következik; lezárják, sétálnak 30–60 m-t, és a második képernyőn
beírják, mi van ott valójában. Kíváncsiság → aha-élmény: a döntést a sarok
mondja ki, nem a gép. A második fázis adata ellenőrzött, a tipp nem bírált.
**Közepes.**

**3. Leltár** — Egy szakaszról N *különböző* tételt gyűjtenek egy fajtából,
egyesével beírva; az app kiszűri az ismétlést. Kompetencia és rácsodálkozás a
sokféleségen. Ellenőrzött, de a gyenge pont a készítő szinonimalistája:
hiányos lista jó találatot buktat. **Közepes.**

**4. Kivárás / Néma perc** — Nincs mit megoldani: a továbblépés gombja 30 mp–4
perc múlva jelenik meg, a szöveg fizikai (álljatok be, tegyétek le a telefont).
Melankólia, tisztelet, kísértetiesség — pont az, amit bármelyik fejtős feladat
kiolt. **Pont és „Helyes!" nem járhat hozzá**, különben elrontja magát.
**Kicsi.** *(Történelmiben rövidebb, némább változatban.)*

---

## TÖRTÉNELMI

**5. Szétosztott leolvasás (Névsor)** — A szerver minden telefonnak *más* sort
vagy pontot oszt ki; az állomás akkor zárul, ha az összes szelet más eszközről
megérkezett. Tisztelet vagy kompetencia, és **senki nem tud a másik helyett
dolgozni**. Ellenőrzött, ha eszközhöz kötjük. **Közepes.** *(Céges, kaland és
városi állomáson ugyanúgy megy.)*

**6. Emlékkönyv** — Mindenki ír egy mondatot a saját telefonján, amiben
szerepelnie kell egy helyben leolvasott adatnak, és a menet végén együtt kapják
vissza az egészet. Meghatottság; nincs helyes mondat, tehát nincs mit
vizsgáztatni. Félig ellenőrzött: a horgony igen, a mondat tartalma nem.
**Közepes.**

**7. Hangos felolvasás** — Egy szerep telefonján megjelenik egy rövid korabeli
forrásszöveg, amit hangosan fel kell olvasnia; a továbblépés a *többiek*
telefonján nyílik. Meghatottság — az elhangzott mondat súlya más.
**Bizalmi.** Max. öt mondat, csendes zug, **soha ne pontozd**. **Közepes.**

**8. Sorskártya** — Minden játékos egy dokumentált, névvel azonosított személy
krónikáját viszi végig több állomáson át. Felelősség; ma nincs játékosonkénti,
állomásokon átívelő szál. Kikötés: **kitalált személy tilos**, a sors nem
függhet a teljesítménytől, nincs pont. **Nagy.**

---

## KALAND

**9. Körzet** — Egy téren 3–6 mikropont, mindenki más ponthoz indul a saját
telefonjával, és mind érinteni kell; a tábla mutatja, melyik hiányzik. Izgalom
és összetartozás a beérkezésnél — **a legjobban szétosztható javaslat**.
Ellenőrzött. **Az eredeti visszaszámláló kivéve:** óra + városi mozgás =
futás. **Nagy.**

**10. Roham** — Megnyomják a „Most!"-ot, és nagy, látható óra alatt kell N
adatot leolvasni a helyszín *egy zónán belüli* sarkairól. Sürgetés és
szorongás — ma ezt csak a kvíz adja. Félig: amíg az indítás nem
szerver-esemény, a stopper újratöltéssel csalható. **Közepes.**

**11. Párbaj** — A telefonok két félre osztják a csapatot, mindkét fél a saját
tükörfeladatát olvassa le, és a szerver jegyzi, ki küldte be előbb helyesen.
Versengés és diadal. **A vesztestől soha nem veszünk el pontot, a felosztás
véletlen, és családi/céges pályán nem használható.** **Nagy.**

---

## CSALÁDI

**12. Alulról és felülről** — Két válaszmező: az egyik adat csak guggolva,
gyerekmagasságból olvasható, a másik csak felnézve; mindkettő kell a pontért.
Összetartozás — **nem kedvezmény, hanem testméret szerinti osztás**. Az alsó
adat legyen véset, ne matrica. **Kicsi.**

**13. Mutogatós** — Egy játékos telefonján megjelenik egy kép a helyszínről
(szobor testtartása, dombormű foglalkozása), szó nélkül el kell játszania.
Huncutság — és **a nyolcéves objektíven jobb benne**. A kitalálás ellenőrzött,
a némaság bizalmi. **Közepes.**

**14. Nála a megoldás** — Egy szerep lát valamit, amit a többiek nem, és csak
beszéddel vezetheti őket. Kompetencia és felelősség: **a birtoklás cserél
gazdát, nem a nehézség csökken**. Csak rövid, forgalommentes szakasz, és
mindenkinél maradjon a telefonja. **Közepes.**

---

## CÉGES

**15. Vaktipp** — Mindenki elzárva beír egy tippet ugyanarra a kérdésre, és
amíg az utolsó be nem küldött, senki nem látja a többiekét. Derű és versengés
— **ez a főnök-csapda egyetlen szerkezeti ellenszere**. Ellenőrzött, **de csak
ha a szerver tartja vissza**: a mai lánc-tábla azonnal kiadja a válaszokat.
**Nagy.**

**16. Irányító** — Egyvalakinél a kérdés, de nincs beküldő mezője; a többieknél
mező van, kérdés nincs. Bizalom: az írnoknak ellenőrzés nélkül el kell fogadnia
a másik leolvasását. **A kiosztás iránya nem fordítható meg** (aktív →
irányító, csendes → írnok), különben pont a kínos játék jön vissza.
**Közepes.**

**17. Visszamondó** — Előbb mindenki válaszol egy zárt listás kérdésre, aztán a
telefon *másvalaki* válaszát kérdezi vissza tőle. Összetartozás: a csendben
maradó válasza kötelező nyersanyag lesz. Intim kérdés tilos, és **soha ne
lássa senki, kit nem találtak el**. **Nagy.**

**18. Elismerés-névsor (záró állomás)** — Mindenki megnevez egy másik
csapattagot, és leírja, mit *csinált*, ami nélkül nem jutottak volna tovább;
magát nem választhatja, és olyat sem, akit már megneveztek. Tisztelet,
matematikai garanciával: **mindenkiről pontosan egy mondat születik**. Nincs
pont, nincs „Helyes!". **Közepes.**

---

## HORROR

**19. Két szemtanú** — A rendszer két külön nézőpontba küldi a csapat két
felét, mindkettő leírja, mit lát ugyanabból a dologból, és a végén csak annyi
derül ki, hogy **egyeznek-e**. Gyanakvás és kísértetiesség — nincs helyes
válasz, tehát nincs mit megmagyarázni. **Vagy egyezés-bírálat, vagy
helyesség-bírálat — a kettő együtt megszelídíti.** **Nagy.**

**20. Közeleg (forró-hideg)** — Nincs térkép, nincs nyíl, csak egy méterszám,
ami lépésenként frissül; a csapat szétszóródik, összeveti a számokat, és a
fogyásból következteti ki az irányt. Veszélyérzet, izgalom, majd diadal — **a
mai gps előre megmutatja a célt, és ezzel elveszi az egészet**. 25 m alatti
sugár nem engedhető, és a cél nyilvános, kivilágított, úttest-keresztezés
nélkül elérhető hely, lint-kapuval. **Közepes.**

---

## Amit elvetettünk

**Biztonság miatt — nem ízlés kérdése:**

- **Maradj a helyeden** — a bukás feltétele az, hogy valaki *elmegy* egy sötét
  helyről: **a helyes biztonsági reakciót bünteti**. Műszakilag is hazug:
  állva is ±20 m a sodródás.
- **A Körzet visszaszámlálója** — a típus maradt, az óra ment.
- **Az Irányító „telefon nélkül induló" fele** — senkit nem küldünk el készülék
  nélkül a városba.

**Összevonva:** „Ki jár közelebb?" → Vaktipp · „Egyezés" → Két szemtanú ·
„Körbe" → Névsor · „Néma perc" → Kivárás · „Forró-hideg" → Közeleg ·
„Hiányzik a listáról" → a Leltár második módja · „Nála a megoldás" + „A gyerek
vezet" + „Irányító (kaland)" → **egy** típus.

**Meglévő típus átcímkézése:** „A gyerek vezet" önmagában (gps +
kijelző-elrejtés szerep szerint — konfigréteg, nem új típus) · „Ne nézz oda"
önmagában (szabály, amit a rendszer nem tud betartatni — a Memória módjaként
megmaradt).
