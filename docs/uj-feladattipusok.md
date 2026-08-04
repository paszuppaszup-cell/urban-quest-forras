# Négy új feladattípus — felépítési terv

Elfogadva: **Mérés**, **Akkor és most**, **Tét**, **Kérdezz meg valakit**.

Ez a dokumentum azt írja le, hogyan épül fel mind a négy a weboldalon — a
migrációtól a lejátszó felületéig. Nem kód, hanem terv: azt rögzíti, mit hova
kell tenni, és hol vannak a csapdák.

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
| 4 | `feladatok.js` `alapCfg()` + `solutionFor()` | a szerkesztő mezői és a `config` alakja |
| 5 | `publish_course` → csomag | a `cfg` és a saját mezők befagyasztása |
| 6 | `uq-play-src.js` | a csomagból a lejátszó feladat-objektumába |
| 7 | `jatszas.js` `renderPlayAnswer()` | a válasz-felület |

### Amit a gépezetről tudni kell

**A válasz-összehasonlítás sokkal engedékenyebb, mint amilyennek látszik.**
A `norm_answer()` kisbetűsít, leszedi az ékezeteket, és **minden nem
alfanumerikus jelet töröl**. Tehát `„18 lépés"` → `18lepes`, `„18"` → `18`.
Ebből következik két dolog:

- számválasznál nem kell új összehasonlító — a szám ugyanúgy hash-elhető;
- **tűrést felsorolással adunk**: 18–24 lépés = hét elem az `accepted` tömbben.

**A megoldás sosem utazik nyersen.** A csomagba `salt` + `answer_hashes`
kerül, a kliens SHA-256-tal ellenőriz (`uq-play-check.js`), a pontot viszont
mindig a szerver számolja a `version_answers` alapján. Új típusnál ezért
elég az `expected` tömböt helyesen feltölteni — a többi magától megy.

**Tömb-válasz már megoldott.** Az `answer_matches` a JSON-tömböt `|` jellel
fűzi össze, sorrendhelyesen. Amire a puzzle épül, azt egy új típus is
használhatja.

### Egy egyszerűsítés, ami sok munkát spórol

A [játékpszichológia-skill](../.claude/skills/jatek-pszichologia/SKILL.md)
`TASKFIT` mátrixa **csak a varázsló generátorát vezérli**. Ismeretlen típusra
semleges rangot ad vissza, tehát a varázsló nem törik el — csak addig nem
fogja magától ajánlani az új típust, amíg a 23 sor be nem kapja.

**Ezért a kidolgozás két lépcsőben mehet:**

- **A. lépcső — kézi típus.** 1–7. pont. A szerző beteheti a feladatot, a
  játékos megoldja, a szerver pontoz. A varázsló nem ajánlja.
- **B. lépcső — generálható típus.** A `TASKFIT` 23 sorának bővítése, a
  `pv-tasks.js` `candidates()` és legalább egy sablon. Utána **kötelező** a
  104 kombinációs lefedettség-próba, adat nélküli állomásokkal.

A B. lépcső bármikor ráépíthető az A-ra. Aki csak kipróbálni akarja a
típust egy pályán, annak az A. elég.

---

## 1. Mérés — `meres`

> Megszámolnak vagy kimérnek valamit, ami csak ott áll elő.

**Ellenőrzött**, valódi téttel. Ez az egyetlen a négyből, ami **hat embert hat
külön helyre kényszerít**: ha a szerző szektorokra bontja a számlálást, a
részszámok csak együtt adják ki az összeget.

### A szerkesztő

```
Mit kell megszámolni?     [szöveg]   → question
Mértékegység              [szöveg]   → cfg.egyseg    ("ablak", "lépés", "név")
A helyes érték            [szám]     → cfg.ertek
Tűrés (±)                 [szám]     → cfg.tures     (0 = pontos egyezés)
Szektorokra bontva?       [kapcsoló] → cfg.szektorok: ["Bal szárny", "Középső", ...]
```

### `config` alak

```js
case 'meres': return { egyseg: 'darab', ertek: 12, tures: 0, szektorok: [] };
```

### A megoldás előállítása — `solutionFor()`

Itt dől el a tűrés. **Nem min–max ellenőrzés, hanem felsorolás**, mert a
meglévő `answer_matches` pontos egyezést néz:

```
ertek = 21, tures = 3  →  accepted: ['18','19','20','21','22','23','24']
```

Korlát: a tűrés legyen legfeljebb ±10, különben az `expected` tömb
értelmetlenül hosszúra nő. A szerkesztő ezt jelezze.

### A lejátszó felülete

Számbillentyűzet — a `kod` típus `drawCodePad()`-je már majdnem ez, csak
ott kódot ír be. Új ág kell, de a billentyűzet újrahasznosítható.
Szektoros módban N mező jelenik meg, alattuk az összeg élőben számolódik, és
a beküldés az összeget küldi.

### `kind_auto_ok`

**Nem** kerül bele. Valódi válasz van, tehát a szerver bírálja el.

---

## 2. Akkor és most — `akkormost`

> A telefon egy régi fényképet mutat pontosan arról a szögről, és meg kell
> nevezni, mi tűnt el vagy változott.

**Ellenőrzött**, és ez a **legkisebb kódmunka** a négyből: a `tasks.image`
oszlop és a lejátszó képmegjelenítése már megvan. Ez az egyetlen típus, ami
áthidalja a „fejek fel vagy fejek le" kizárást — a megoldás a kijelző és a
helyszín *különbségében* lakik.

### A szerkesztő

```
Archív kép                [képfeltöltés] → tasks.image   (a meglévő úton!)
A kép forrása / jogállása [szöveg]       → cfg.forras    KÖTELEZŐ
Kérdés                    [szöveg]       → question
Elfogadott válaszok       [lista]        → cfg.accepted
```

A `cfg.forras` **nem díszítés**: archív fotónál a jogtisztaság a szerző
felelőssége, és a mezőnek láthatóvá kell tennie. A `course_lint` adjon
figyelmeztetést, ha üres.

### `config` alak

```js
case 'akkormost': return { forras: '', accepted: [''], tolerant: true };
```

A megoldás-előállítás a `szoveg` típusét másolja — ott már megvan.

### A lejátszó felülete

A `szoveg` ágának változata: felül a **régi kép**, alatta a kérdés és egy
szabadszavas mező. A kép legyen **koppintásra nagyítható** — ez a feladat
lényege, hogy össze lehessen vetni a valósággal.

### Csapdák

- A kép **tényleg arról a szögről** készüljön, különben a feladat
  megoldhatatlan. Ez szerzői fegyelem, kód nem védi ki.
- Ne adjuk el csapatfeladatnak: egy telefon, hat szempár — gyengén osztható.

---

## 3. Tét — `tet`

> Válaszolnak és pontot tesznek rá, de nem tudják meg most, hogy igazuk
> volt-e. Minden tét a pálya végén fizet egyszerre.

**Teljesen ellenőrzött — csak a visszajelzés késik.** Ez a legérdekesebb a
négyből, mert **nem egyszerűen típus, hanem hiányzó képesség**: ma a gépi
bírálat és az ünneplés elválaszthatatlan, és pontosan ezért szorult minden
törékeny érzés két bizalmi típusra.

### A döntés, amit előre meg kell hozni

Kétféleképpen építhető:

- **(a) Önálló típus** — `kind = 'tet'`, saját config. Egyszerűbb, de csak
  egyfajta kérdést tud.
- **(b) Kapcsoló a meglévő típusokon** — `cfg.kesleltetett = true` a `kviz`,
  `szoveg`, `meres` fölött. Több munka, viszont **az egész rendszert
  felszabadítja**: bármelyik ellenőrzött típus használható lesz törékeny
  érzésnél, mert nem lesz ünneplő „helyes!".

**Javaslatom: (b).** Az (a) egy típus, a (b) egy képesség — és a skill 4.
elve szerint épp az ünneplő visszajelzés a fő korlát.

### Ami a lejátszóban változik

A `renderPlayAnswer` beküldés utáni ága ma azonnal kiírja az eredményt. A
késleltetett módban helyette:

```
"Rögzítettük. Hogy igazad volt-e, a végén derül ki."
```

A pont **ugyanúgy megy** a `session_events`-be `is_correct`-tel — a szerver
oldalán semmi nem változik. Csak a kliens hallgat.

### Ami az összegzőben változik

Új szakasz kell a végére: **„A tétjeid"** — soronként a kérdés, a te
válaszod, a helyes válasz, és hogy hozott-e pontot. Ez a típus jutalma; enélkül
a késleltetés csak elvesz.

### Csapda

A feladat **átugorható** kell legyen, és az átugrott tét ne fizessen. A
`session_events` `skipped` mezője ezt már tudja.

---

## 4. Kérdezz meg valakit — `kerdezz`

> Megszólítanak egy szolgálatban lévő embert, és tőle szereznek meg egy
> adatot, ami sehol nincs kiírva.

**A válasz ellenőrizhető, a kérdezés ténye örökre bizalmi.** Ezt a felületen
sem szabad összemosni: a játékos a választ küldi be, nem azt, hogy tényleg
megkérdezte-e.

Ez a legnagyobb érzelmi újdonság — a helyszínen élő ember ma teljesen kimarad
a rendszerből.

### A szerkesztő

```
Kit szólítsanak meg?      [szöveg] → cfg.kit       ("a pénztárost")
Mit kérdezzenek?          [szöveg] → question
Elfogadott válaszok       [lista]  → cfg.accepted
Ha nincs ott senki        [szöveg] → cfg.tartalek  KÖTELEZŐ
```

### A kötelező tartalék-ág

Ez a típus a valóságra épül, a valóság pedig **zárva lehet**. Ezért:

- a `cfg.tartalek` **kötelező** — a `course_lint` blokkolja a közzétételt,
  ha üres (nem figyelmeztet: blokkol);
- a lejátszóban egy **„Nincs ott senki"** gomb mindig látszik, ami a
  tartalék-szöveget mutatja, és **büntetés nélkül** enged tovább;
- az átugrás `skipped: true`-val megy fel, tehát pontot nem ad, de nem is ront.

### Amit a szerzőnek ki kell írni

A szerkesztőben látszódjon figyelmeztetés: **ne küldjük a játékost olyan
emberhez, akinek ez munka közben zavaró.** Portás, pénztáros, információs
pult igen; sorban álló idegen nem.

### A lejátszó felülete

A `szoveg` ág változata, két többlettel: felül a **„Kit kérdezz meg"** doboz
kiemelve, alul a **„Nincs ott senki"** kimenet.

---

## Sorrend, amit javaslok

1. **Akkor és most** — a legkisebb kód, azonnal látható eredmény, és
   megtanítja a láncot egy egyszerű típuson.
2. **Mérés** — kicsi kód, nagy nyereség: ez hozza az igazi csapatosztást.
3. **Tét** — közepes, de ez oldja fel a rendszer fő szorítását, és utána a
   többi típus is használható törékeny érzésnél.
4. **Kérdezz meg valakit** — kicsi kód, de nagy szerzői munka és sok
   élességi kérdés (tartalék-ág, illemszabály).

Mind a négy **A. lépcsőben** indul. A `TASKFIT` bővítése és a 104-es
lefedettség-próba akkor jön, amikor a varázslónak is ajánlania kell őket.

---

## Nyitott kérdések

- **Tét: (a) vagy (b)?** Én a (b)-t javaslom, de ez terméktervezési döntés.
- **Mérés szektorokkal:** az első körben elég a sima számlálás? A szektoros
  osztás külön munka, és önmagában is működik nélküle.
- **Akkor és most:** honnan lesz archív fotó? Fortepan jogtiszta forrás, de
  minden képnél egyedileg kell nézni a feltételeket.
