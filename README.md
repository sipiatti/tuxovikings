# Tuxo Vikings v0.3.0

**Magyar (HU)** | **[English (EN)](#english-en)**

Oldalnézetes, csempés, kooperatív fejtörő-platformjáték három viking pingvinnel, **3 epizóddal és 15 pályával**, a Tuxo játékcsalád pasztell stílusában. Egy pálya csak akkor teljesül, ha **mindhárom pingvin** eléri a kijáratot!

## A három viking pingvin
1. **Villám** *(Gyors ugró)* — **Csak Villám tud ugrani!** Gyorsan fut, nagyot ugrik, rohammal (`F` / `Z`) áttöri a repedt falakat, és biztonságosan úszik a vízben.
2. **Bárdos** *(Harcos)* — Nem tud ugrani (létrát, liftet és kampót használ); karddal harcol (`F` / `Z`), távolsági jégnyilat lő (`G` / `X`), és kampójával (`E` / `C`) kampópontokra lendül vagy távoli kapcsolókat húz meg.
3. **Pajzsi** *(Pajzshordozó)* — Nem tud ugrani (létrát, liftet, szélcsatornát és siklást használ); elöl tartott pajzsával kivédi a lövedékeket; a feje fölé emelve (`F` / `Z`) lassan siklik, felszáll a szélcsatornákban, kivédi a jégcsapokat és lépcsőként használható.

## Indítás
```bash
./tuxovikings.sh
# vagy:
python3 -m tuxovikings [--lang hu|en] [--mute]
```

## Irányítás
| Művelet | Billentyű |
|---|---|
| Mozgás / Ládák tolása | `←` / `→` vagy `A` / `D` |
| Ugrás *(csak Villám!)* / Létra / Úszás | `Space`, `↑` / `↓` (`W` / `S`) |
| Pingvin váltás | `Tab`, `1` / `2` / `3` vagy kattintás a portréra |
| Fő képesség (roham / kard / pajzs) | `F` / `Z` / `J` |
| Másodlagos (Bárdos jégnyíl) | `G` / `X` / `K` |
| Kampó / Kapcsoló | `E` / `C` / `L` |
| Tárgy átadása szomszédnak | `T` |
| Hal elfogyasztása (+1 HP) | `Q` |
| Újrakezdés ellenőrzőponttól / elölről | `R` / `Shift+R` |
| Zene / SFX ki-be | `M` / `Shift+S` (vagy kattintható ikonok) |
| Súgó / Menü | `F1` / `Esc` |

## Epizódok és pályák (15 pálya)
### 1. epizód: Kiképző Fjord *(4 bevezető pálya)*
1. **Villám próbája** — úszás, kapcsoló és repedt fal áttörése.
2. **Bárdos pengéje és kampója** — kard/jégnyíl, kampós átlendülés és lift.
3. **Pajzsi oltalma** — lövedék kivédése, pajzs-lépcső és siklás.
4. **A három viking próbája** — mindhárom pingvin képessége együtt.

### 2. epizód: Kristálybánya *(5 nehéz pálya)*
5. **Csúszós tárna** — csúszós jég, tolható láda, nyomólap, vízi kulcs és ellenőrzőpont.
6. **A jégszél kürtője** — szélcsatorna, hulló jégcsapok és repülő denevérek.
7. **Pajzsos őrség** — osztott csapatkezdés és hátulról támadható pajzsos őrök.
8. **A fagyott labirintus** — időzített karok, jégcsapok, szélkürtő és kétkulcsos kapu.
9. **A Jégóriás csarnoka (Főellenség)** — harc a jéggolyókat hajító Jégóriás ellen!

### 3. epizód: Láva-erőd *(6 mesterpálya)*
10. **Futószalag-kohó** — futószalagok, időzített zúzók, ládás nyomólap és hűtőmedence.
11. **Kétfrontos ostrom** — Bárdos fentről nyit utat az alsó csapatnak, két kulcs a végén.
12. **Az időzített kapuk** — futószalagos időzített kapufutam és pajzsos őr megkerülése.
13. **Zúzó-alagút** — eltolt fázisú zúzók, lövészek és dupla kampópontos szakadék.
14. **A citadella próbája** — minden játékmechanika egy nagy, többképernyős fejtörőben.
15. **A Magmasárkány trónja (Főellenség)** — végső csata a tűzgolyókat fújó Magmasárkány ellen!

---

## English (EN)

Side-view, tile-based co-op puzzle platformer featuring three pastel Viking penguins across **3 themed episodes and 15 handcrafted levels**. A level is completed only when **all three penguins** reach the exit! Classic rule: **only Flash (Villám) can jump** — Blade and Buckler rely on ladders, elevators, grappling hooks, updrafts, and shield-gliding.

### Episodes & Levels
- **Episode 1: Training Fjord** (Levels 1–4) — Tutorial levels teaching Flash, Blade, Buckler, and teamwork.
- **Episode 2: Crystal Ice Mine** (Levels 5–9) — Slippery ice, pushable crates, pressure plates, updraft wind vents, falling icicles, flying bats, shielded guards (hit from behind!), mid-level checkpoints, secret crystals, and the **Frost Golem** boss.
- **Episode 3: Volcanic Citadel** (Levels 10–15) — Conveyor belts, timed crushers, split-party sieges, timed levers, double-hook chasms, and the **Magma Drake** final boss.

### Launch
```bash
./tuxovikings.sh --lang en
# or:
python3 -m tuxovikings --lang en [--mute]
```

### License
MIT License — Copyright (c) 2026 Siposs Attila.  
Bundled font: Baloo 2 (SIL Open Font License 1.1, see `tuxovikings/assets/fonts/OFL.txt`).
