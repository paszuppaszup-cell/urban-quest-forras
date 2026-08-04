# Négy új feladattípus — felépítési terv

Elfogadva: **Mérés**, **Akkor és most**, **Tét**, **Kérdezz meg valakit**.

Ez a dokumentum azt írja le, hogyan épül fel mind a négy a weboldalon: milyen
elemeket hozok létre, hogyan lehet őket beállítani, és mit tud majd velük
kezdeni a **készítő** és a **játékos**. Nem kód, hanem terv.

---

## 0. A közös lánc

Minden feladattípus ugyanazon a hét ponton megy át. Ha bármelyik kimarad, a
típus vagy nem menthető, vagy nem jut el a játékosig — a korábbi „Gyorsasági"
pontosan az 1. pontnál bukott el: benne van a `kind_auto_ok`-ban, de a CHECK
nem ismeri, tehát **soha nem menthető**.

| # | Hol | Mi történik |
|---|---|---|
| 1 | `tasks_kind_check` | az új `kind` érték átengedése — **migráció** |
| 2 | `kind_auto_ok()` | ingyen pont, vagy valódi ellenőrzés |
| 3 | `publish_course` → `version_answers` | mi kerül az `expected` tömbbe |
| 4 | `feladatok.js` `alapCfg()` + `renderTypeConfig()` + `solutionFor()` | a szerkesztő mezői és a `config` alakja |
| 5 | `publish_course` → csomag | a `cfg` befagyasztása |
| 6 | `uq-play-src.js` | a csomagból a lejátszó feladat-objektumába |
| 7 | `jatszas.js` `renderPlayAnswer()` | a válasz-felület |

### Amit a gépezetről tudni kell

**A válasz-összehasonlítás engedékenyebb, mint amilyennek látszik.** A
`norm_answer()` kisbetűsít, leszedi az ékezeteket, és **minden nem
alfanumerikus jelet töröl**: `„18 lépés"` → `18lepes`, `„18"` → `18`. Ebből
két dolog következik:

- számválasznál nem kell új összehasonlító — a szám ugyanúgy hash-elhető;
- **tűrést felsorolással adunk**: 18–24 lépés = hét elem az `accepted` tömbben.

**A megoldás sosem utazik nyersen.** A csomagba `salt` + `answer_hashes`
kerül, a kliens SHA-256-tal ellenőriz (`uq-play-check.js`), a pontot viszont
mindig a szerver számolja. Új típusnál elég az `expected` tömböt helyesen
feltölteni.

**Tömb-válasz már megoldott.** Az `answer_matches` a JSON-tömböt `|` jellel
fűzi össze, sorrendhelyesen.

### Két lépcső, ami sok munkát spórol

A `TASKFIT` mátrix **csak a varázsló generátorát** vezérli, és ismeretlen
típusra semleges rangot ad — tehát nem törik el tőle semmi.

- **A. lépcső — kézi típus.** 1–7. pont. A készítő beteheti, a játékos
  megoldja, a szerver pontoz. A varázsló nem ajánlja.
- **B. lépcső — generálható típus.** A `TASKFIT` 23 sorának bővítése,
  `pv-tasks.js` `candidates()`, legalább egy sablon, és utána **kötelező** a
  104 kombinációs lefedettség-próba.

Mind a négy **A. lépcsőben** indul.

---

## 1. Amit MINDEN feladat már most tud

Ezt a négy új típus **örökli** — nem kell újra megépíteni, és a készítőnek
mindegyiknél rendelkezésére áll:

| Beállítás | Hol | Mit csinál |
|---|---|---|
| **Kérdés / feladatszöveg** | `feTitle` | a fő szöveg |
| **Pontérték** | `points` | XP; élőben látszik a jelvényen |
| **Tippek** | `feHints`, `feAddHint` | több tipp, **egyenként saját pontlevonással** |
| **Kép** | `feMediaGrid`, `feMediaPick` | a feladathoz tartozó kép |
| **Videó** | `feVideoAdd` | YouTube / Vimeo / feltöltött |
| ~~**Időkorlát**~~ | `time_limit_s` | **NEM működik** — lásd alább |
| **Csapatlánc** | `feRelay*` | szétváló váltófeladat, szerep + türelmi idő |
| **Élő előnézet** | `fePhone`, `fePlay` | a valódi lejátszó fut iframe-ben |

### Az időkorlát ma látszat-vezérlő

A szerkesztő elmenti a `time_limit_s` értéket (`admin.js:157`,
`allomasok.js:587`), de **a lejátszó soha nem olvassa** — sem a `jatszas.js`,
sem a `uq-play-src.js` nem hivatkozik rá. A készítő tehát beállíthat
időkorlátot, a játékosnál viszont **nincs futó óra**, és semmi nem történik a
lejárta után.

Ennek két következménye van a négy új típusra:

- **Nem építhetek rá.** Ahol időzár kell (Kivárás, Roham), ott a saját órámat
  kell megcsinálni, nem a meglévő mezőre hivatkozni.
- **Külön javítandó tétel.** Vagy kösd be a lejátszóba, vagy vedd ki a
  szerkesztőből — a mostani állapot azt ígéri a készítőnek, ami nem történik meg.

A játékos oldalán szintén minden feladatnál ott van:

- **Tipp-sor** (`tippSorHTML`) — pontlevonás ellenében;
- **„Feladat átugrása"** (`uqPlaySkip`) — `skipped: true` megy a szervernek, pont nélkül;
- a **megoldás** átugrás után a szervertől jön, nem a csomagból.

### A szerkesztő építőkészlete

Az új paneleket ezekből rakom össze — mind létezik, nem tervezek új
komponenst:

`fe-fg` (mezőcsoport címkével) · `ed-field` (beviteli keret) · `ed-select`
(legördülő) · `fe-row2` (két mező egy sorban) · `fe-list` + `fe-item` +
`fe-add` + `fe-rm` (bővíthető lista) · `fe-mv` (fel/le rendezés) ·
`toggleRow()` (kapcsoló címmel és alcímmel) · `req` (kötelező jelölő) ·
`fe-hint-note` (halk magyarázat a címke mellett)

---

## 2. Mérés — `meres`

> Megszámolnak vagy kimérnek valamit, ami csak ott áll elő.

**Ellenőrzött**, valódi téttel. Ez az egyetlen a négyből, ami **hat embert hat
külön helyre kényszerít**.

### Amit a készítő lát és beállít

| Elem | Komponens | Mire jó |
|---|---|---|
| **Mit számoljanak?** | `fe-fg` + `ed-field` | a fő kérdés (pl. „Hány ablak van a második emeleten?") |
| **Mértékegység** | `ed-field` | „ablak", „lépés", „név" — a játékosnál a mező mellett jelenik meg |
| **Helyes érték** | `ed-field` szám `req` | a pontos szám |
| **Tűrés (±)** | `ed-field` szám, 0–10 | 0 = pontos egyezés |
| **Szektorokra bontás** | `toggleRow` | ha be, előjön a lista |
| **Szektorok** | `fe-list` + `fe-add` + `fe-mv` | „Bal szárny", „Középső", „Jobb szárny" |

**A tűrés melletti élő magyarázat** (`fe-hint-note`): *„21 ±3 → 18-tól 24-ig
fogadjuk el (7 érték)."* Ez azért kell, mert a tűrés a háttérben felsorolássá
alakul, és 10 fölött értelmetlenül hosszú lenne — a szerkesztő ezért 10-nél
megállítja, és kiírja, miért.

### Amit a játékos lát és tehet

- **Nagy számbillentyűzet** — a `kod` típus `drawCodePad()`-jének változata,
  de nem N fix jegy, hanem szabad hosszúságú szám, `⌫` és **„Kész"** gombbal.
- A mező mellett **a mértékegység** végig látszik, hogy ne kelljen találgatni,
  mit vár a feladat.
- **Szektoros módban** annyi kis mező jelenik meg, ahány szektor van, a
  nevükkel; alattuk **élőben összeadódik az összeg**, és a beküldés az
  összeget küldi. Így a csapat szétoszthatja magát, és mégis egy válasz megy be.
- Tipp és átugrás a szokásos módon.

### Háttér

```js
alapCfg:  { egyseg: 'darab', ertek: 12, tures: 0, szektorok: [] }
solution: ertek=21, tures=3 → accepted: ['18','19','20','21','22','23','24']
kind_auto_ok: NEM (valódi válasz van)
```

---

## 3. Akkor és most — `akkormost`

> A telefon egy régi fényképet mutat pontosan arról a szögről, és meg kell
> nevezni, mi tűnt el vagy változott.

**Ellenőrzött**, és ez a **legkisebb kódmunka**: a `tasks.image` oszlop és a
képmegjelenítés már megvan. Ez az egyetlen típus, ami áthidalja a „fejek fel
vagy fejek le" kizárást — a megoldás a kijelző és a helyszín *különbségében*
lakik.

### Amit a készítő lát és beállít

| Elem | Komponens | Mire jó |
|---|---|---|
| **Archív kép** | a meglévő `feMediaPick` | a régi fotó — **nem új feltöltő** |
| **A kép forrása** | `ed-field` `req` | pl. „Fortepan / 12345" — jogállás |
| **Kérdés** | `feTitle` | „Mi tűnt el a tér közepéről?" |
| **Elfogadott válaszok** | `fe-list` + `fe-add` | ugyanaz, mint a `szoveg`-nél |
| **Tűrés-kapcsolók** | `toggleRow` ×2 | ékezet/kisbetű · kulcsszó-egyezés |

A **forrás mező kötelező**, és a `course_lint` figyelmeztet, ha üres. Archív
fotónál a jogtisztaság a készítő felelőssége, és a mezőnek ezt láthatóvá kell
tennie — nem elrejtve, hanem a kép mellett.

### Amit a játékos lát és tehet

- Felül a **régi kép**, nagy méretben, alatta a kérdés és egy szabadszavas mező.
- A kép **koppintásra teljes képernyőre nagyítható** — ez a feladat lényege,
  hogy tényleg össze lehessen vetni a valósággal. Enélkül a típusnak nincs értelme.
- A képen felirat: **„Ez a hely régen"** + a forrás halványan.
- Tipp és átugrás a szokásos módon.

### Háttér

```js
alapCfg:  { forras: '', accepted: [''], tolerant: true, keyword: false }
solution: a `szoveg` típusét másolja
kind_auto_ok: NEM
```

---

## 4. Tét — `tet`

> Válaszolnak és pontot tesznek rá, de nem tudják meg most, hogy igazuk
> volt-e. Minden tét a pálya végén fizet egyszerre.

**Teljesen ellenőrzött — csak a visszajelzés késik.** Ez a legérdekesebb a
négyből, mert **nem típus, hanem hiányzó képesség**: ma a gépi bírálat és az
ünneplés elválaszthatatlan, és pontosan ezért szorult minden törékeny érzés
két bizalmi típusra.

**Javaslatom: ne önálló típus legyen, hanem kapcsoló a meglévőkön.** Az (a)
változat egy típus, a (b) egy képesség — és a skill 4. elve szerint épp az
ünneplő visszajelzés a fő korlát.

### Amit a készítő lát és beállít

Új mezőcsoport a `kviz`, `szoveg`, `meres` és `akkormost` panel **alján**:

| Elem | Komponens | Mire jó |
|---|---|---|
| **Késleltetett ítélet** | `toggleRow` | „A játékos csak a pálya végén tudja meg, jó volt-e" |
| **Visszajelzés szövege** | `ed-field` | mit írjon ki beküldés után (alap: „Rögzítettük.") |
| **Tét-szorzó** | `ed-select` | 1× · 2× · 3× — a késleltetés vállalásáért több pont |

A **szorzó** teszi valódi téttté: aki vállalja, hogy nem tudja meg azonnal,
többet kaphat. A pontérték a meglévő `points` mezőből jön, a szorzó azt
sokszorozza.

### Amit a játékos lát és tehet

- A feladat felett **egy halk sáv**: *„Tét — az eredményt a végén tudod meg"*,
  és ha van szorzó, a **2× / 3×** jelvény.
- Beküldés után **nincs zöld pipa és nincs piros kereszt** — csak a készítő
  szövege és a továbblépés. Ez az egész lényege.
- Az **összegzőben új szakasz: „A tétjeid"** — soronként a kérdés, a saját
  válasz, a helyes válasz, és hogy hozott-e pontot. Enélkül a késleltetés csak
  elvesz; ez a jutalom.
- **Átugorható**, és az átugrott tét nem fizet.

### Háttér

A szerver oldalán **semmi nem változik** — a pont ugyanúgy megy a
`session_events`-be `is_correct`-tel. Csak a kliens hallgat.

```js
cfg-bővítés: { kesleltetett: true, kesleltetettSzoveg: 'Rögzítettük.', tetSzorzo: 2 }
```

---

## 5. Kérdezz meg valakit — `kerdezz`

> Megszólítanak egy szolgálatban lévő embert, és tőle szereznek meg egy
> adatot, ami sehol nincs kiírva.

**A válasz ellenőrizhető, a kérdezés ténye örökre bizalmi.** Ezt a felületen
sem szabad összemosni. Ez a legnagyobb érzelmi újdonság — a helyszínen élő
ember ma teljesen kimarad a rendszerből.

### Amit a készítő lát és beállít

| Elem | Komponens | Mire jó |
|---|---|---|
| **Kit szólítsanak meg?** | `ed-field` `req` | „a pénztárost", „a portást" |
| **Mit kérdezzenek?** | `feTitle` | a kérdés szó szerint |
| **Elfogadott válaszok** | `fe-list` + `fe-add` | mint a `szoveg`-nél |
| **Ha nincs ott senki** | `ed-field` `req` | a tartalék-szöveg |
| **Udvariassági emlékeztető** | statikus doboz | figyelmeztetés a készítőnek |

Az **udvariassági doboz** nem beállítás, hanem kiírás a panelben: *„Ne küldd a
játékost olyan emberhez, akinek ez munka közben zavaró. Portás, pénztáros,
információs pult igen — sorban álló idegen nem."*

A **tartalék-mező kötelező**, és itt a `course_lint` **blokkolja** a
közzétételt, ha üres — nem figyelmeztet. Ez a típus a valóságra épül, a
valóság pedig zárva lehet.

### Amit a játékos lát és tehet

- Felül **kiemelt doboz**: *„Kérdezd meg a pénztárost"* — ez a jelenet, nem
  a kérdés.
- Alatta a kérdés és egy szabadszavas mező.
- Alul mindig látszó **„Nincs ott senki"** gomb: megmutatja a tartalék-szöveget,
  és **büntetés nélkül** enged tovább (`skipped: true` — pontot nem ad, de nem
  is ront).
- Tipp és átugrás a szokásos módon.

### Háttér

```js
alapCfg:  { kit: '', accepted: [''], tartalek: '', tolerant: true }
kind_auto_ok: NEM (a válasz ellenőrzött)
```

---

## 6. Sorrend, amit javaslok

1. **Akkor és most** — a legkisebb kód, azonnal látható eredmény, és
   megtanítja a láncot egy egyszerű típuson.
2. **Mérés** — kicsi kód, nagy nyereség: ez hozza az igazi csapatosztást.
3. **Tét** — közepes, de ez oldja fel a rendszer fő szorítását.
4. **Kérdezz meg valakit** — kicsi kód, nagy szerzői munka.

---

## 7. Nyitott kérdések

- **Tét: önálló típus vagy kapcsoló?** Én a kapcsolót javaslom (5. szakasz).
- **Mérés szektorokkal:** az első körben elég a sima számlálás? Az osztás
  külön munka, és a típus nélküle is működik.
- **Akkor és most:** honnan lesz archív fotó? A Fortepan jogtiszta forrás, de
  képenként egyedileg kell nézni a feltételeket.
