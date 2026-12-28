"""Bilingual HU/EN localization for Tuxo Vikings v0.3.0 (default: Hungarian)."""
from __future__ import annotations

STRINGS: dict[str, dict[str, str]] = {
    "hu": {
        "title": "Tuxo Vikings",
        "subtitle": "Három pingvin, három epizód, 15 fejtörő-pálya!",
        "ep1_name": "1. epizód: Kiképző Fjord",
        "ep1_desc": "4 bevezető pálya — ismerd meg a három pingvin képességeit.",
        "ep1_intro": "A havas kiképző-fjordban Villám, Bárdos és Pajzsi összecsiszolják képességeiket a nagy expedíció előtt.",
        "ep1_outro": "A kiképzés sikeres! A csapat készen áll a mély Kristálybánya rejtélyeire!",
        "ep2_name": "2. epizód: Kristálybánya",
        "ep2_desc": "5 nehéz pálya — csúszós jég, nyomólapok, szélcsatornák, jégcsapok és a Jégóriás!",
        "ep2_intro": "A fagyott Kristálybánya mélyén ősi ajtók, nyomólapok, hulló jégcsapok és pajzsos őrök állják utatokat.",
        "ep2_outro": "A Jégóriás legyőzve! A bánya mélyéről forró kürtők vezetnek a Láva-erőd felé...",
        "ep3_name": "3. epizód: Láva-erőd",
        "ep3_desc": "6 mesterpálya — futószalagok, időzített karok, zúzók és a Magmasárkány!",
        "ep3_intro": "A vulkáni Láva-erőd futószalagjai, időzített zúzói és repülő démonai igazi csapatmunkát követelnek!",
        "ep3_outro": "A Magmasárkány elbukott! Villám, Bárdos és Pajzsi diadalmasan hazatérnek a fjordba!",
        "menu_new_game": "Új játék",
        "menu_continue": "Folytatás",
        "menu_episodes": "Epizódválasztó",
        "menu_language": "Nyelv: Magyar (HU)",
        "menu_help": "Irányítás (F1)",
        "menu_quit": "Kilépés",
        "back": "Vissza",
        "locked": "Zárolva",
        "unlocked": "Elérhető",
        "completed": "Teljesítve",
        "ep_locked_hint": "Teljesítsd az előző epizódot a feloldáshoz!",
        "level_label": "Pálya",
        "start_level": "Indítás (Enter / Space)",
        "next_level": "Következő pálya (Enter)",
        "retry_level": "Újrapróbálás (R / Enter)",
        "retry_checkpoint": "Újra az ellenőrzőponttól (R)",
        "main_menu": "Főmenü",
        "continue_play": "Folytatás",
        "cancel": "Mégse",
        "yes_quit": "Igen, kilépés",
        "confirm_menu_title": "Kilépés a főmenübe?",
        "confirm_menu_body": "A pálya aktuális állása elvész, ha visszalépsz a főmenübe.",
        "confirm_quit_title": "Kilépés a játékból?",
        "confirm_quit_body": "Biztosan bezárod a Tuxo Vikings játékot?",
        "level_complete_title": "Pálya teljesítve!",
        "level_complete_body": "Mindhárom viking pingvin biztonságban elérte a kijáratot!",
        "episode_complete_title": "{ep} — Teljesítve!",
        "penguin_fallen_title": "Egy pingvin kidőlt!",
        "penguin_fallen_body": "{name} elfogyott az életerejéből. Mindenki kell a kijárathoz!",
        "exit_progress": "Kijáratnál: {count}/3",
        "gem_bonus": "Titkos kristály: {got}/{total}",
        "boss_frost_name": "Jégóriás",
        "boss_magma_name": "Magmasárkány",
        "hero_villam_name": "Villám",
        "hero_villam_role": "Gyors ugró",
        "hero_villam_desc": "Csak ő tud ugrani! Gyorsan fut, falat tör (F/Z) és úszik a vízben.",
        "hero_bardos_name": "Bárdos",
        "hero_bardos_role": "Harcos",
        "hero_bardos_desc": "Nem ugrik — karddal üt (F/Z), jégnyilat lő (G/X), kampóval lendül/húz (E/C).",
        "hero_pajzsi_name": "Pajzsi",
        "hero_pajzsi_role": "Pajzshordozó",
        "hero_pajzsi_desc": "Nem ugrik — pajzsa véd elöl, fent (F/Z) siklik, szélben felszáll és lépcső Villámnak.",
        "item_key_gold": "Arany kulcs",
        "item_key_blue": "Kék kulcs",
        "item_key_red": "Piros kulcs",
        "item_key_green": "Zöld kulcs",
        "item_fish": "Friss hal (+1 HP)",
        "item_gem": "Titkos kristály",
        "msg_passed": "{src} átadta: {item} → {dst}",
        "msg_no_neighbor": "Nincs másik pingvin elég közel az átadáshoz!",
        "msg_no_item": "Nincs átadható tárgy!",
        "msg_healed": "{name} megevett egy halat (+1 HP)!",
        "msg_full_hp": "{name} életereje már tele van!",
        "msg_no_food": "Nincs hal a hátizsákban!",
        "msg_door_unlocked": "Ajtó kinyitva ({item})!",
        "msg_switch_toggled": "Kapcsoló átállítva!",
        "msg_switch_timed": "Időzített kapcsoló aktív ({sec} mp)!",
        "msg_wall_broken": "Villám áttörte a repedt falat!",
        "msg_grapple_lever": "Bárdos kampóval meghúzta a kapcsolót!",
        "msg_shield_block": "Pajzsi kivédte a lövedéket!",
        "msg_enemy_shield": "A pajzsos őrt csak hátulról lehet megütni!",
        "msg_picked_up": "{name} felvette: {item}",
        "msg_checkpoint": "Ellenőrzőpont aktiválva! (R: vissza ide)",
        "msg_boss_defeated": "{boss} legyőzve! A kijárat megnyílt!",
        "help_title": "Irányítás — Tuxo Vikings v0.3.0",
        "help_lines": (
            "Mozgás: ← / → vagy A / D  (ládák tolása nekimenve)\n"
            "Ugrás / Létra / Úszás: Space, ↑ / ↓ (W / S)\n"
            "Pingvin váltás: Tab, 1 / 2 / 3 vagy kattintás a portréra\n"
            "Fő képesség (F / Z / J): Villám roham | Bárdos kard | Pajzsi pajzs elöl/fent\n"
            "Másodlagos (G / X / K): Bárdos távolsági jégnyíl\n"
            "Kampó / Kapcsoló (E / C / L): Bárdos kampó | Kapcsoló húzása\n"
            "Tárgy átadása: T  |  Hal (+1 HP): Q  |  Újra: R (Shift+R: pálya eleje)\n"
            "Zene: M  |  SFX: Shift+S  |  Súgó: F1  |  Menü: Esc"
        ),
        "music_label": "Zene",
        "sfx_label": "SFX",
        "press_any_close": "Bezárás: Esc / F1 / Kattintás",
    },
    "en": {
        "title": "Tuxo Vikings",
        "subtitle": "Three penguins, three episodes, 15 co-op puzzle levels!",
        "ep1_name": "Episode 1: Training Fjord",
        "ep1_desc": "4 tutorial levels — learn all three penguins' abilities.",
        "ep1_intro": "In the snowy Training Fjord, Flash, Blade, and Buckler hone their skills before the expedition.",
        "ep1_outro": "Training complete! The trio is ready for the depths of the Crystal Ice Mine!",
        "ep2_name": "Episode 2: Crystal Ice Mine",
        "ep2_desc": "5 hard levels — slippery ice, pressure plates, updrafts, icicles & the Frost Golem!",
        "ep2_intro": "Deep inside the frozen Crystal Mine, ancient gates, pressure plates, falling icicles, and shielded guards await.",
        "ep2_outro": "The Frost Golem is defeated! Hot vents lead onward to the Volcanic Citadel...",
        "ep3_name": "Episode 3: Volcanic Citadel",
        "ep3_desc": "6 master levels — conveyors, timed levers, crushers & the Magma Drake!",
        "ep3_intro": "Conveyor belts, timed crushers, and flying imps of the Volcanic Citadel demand true teamwork!",
        "ep3_outro": "The Magma Drake has fallen! Flash, Blade, and Buckler return home to the fjord in triumph!",
        "menu_new_game": "New Game",
        "menu_continue": "Continue",
        "menu_episodes": "Episode Select",
        "menu_language": "Language: English (EN)",
        "menu_help": "Controls (F1)",
        "menu_quit": "Quit",
        "back": "Back",
        "locked": "Locked",
        "unlocked": "Unlocked",
        "completed": "Completed",
        "ep_locked_hint": "Complete the previous episode to unlock!",
        "level_label": "Level",
        "start_level": "Start (Enter / Space)",
        "next_level": "Next Level (Enter)",
        "retry_level": "Retry Level (R / Enter)",
        "retry_checkpoint": "Retry from Checkpoint (R)",
        "main_menu": "Main Menu",
        "continue_play": "Continue",
        "cancel": "Cancel",
        "yes_quit": "Yes, quit",
        "confirm_menu_title": "Return to Main Menu?",
        "confirm_menu_body": "Current level progress will be lost if you return to the menu.",
        "confirm_quit_title": "Quit the game?",
        "confirm_quit_body": "Are you sure you want to close Tuxo Vikings?",
        "level_complete_title": "Level Complete!",
        "level_complete_body": "All three Viking penguins reached the exit safely!",
        "episode_complete_title": "{ep} — Complete!",
        "penguin_fallen_title": "A penguin fell!",
        "penguin_fallen_body": "{name} ran out of health. Everyone must reach the exit!",
        "exit_progress": "At exit: {count}/3",
        "gem_bonus": "Secret crystal: {got}/{total}",
        "boss_frost_name": "Frost Golem",
        "boss_magma_name": "Magma Drake",
        "hero_villam_name": "Flash",
        "hero_villam_role": "Speedy Jumper",
        "hero_villam_desc": "Only Flash can jump! Runs fast, smashes cracked walls (F/Z), and swims.",
        "hero_bardos_name": "Blade",
        "hero_bardos_role": "Warrior",
        "hero_bardos_desc": "Cannot jump — sword (F/Z), ice-arrow (G/X), grappling hook (E/C).",
        "hero_pajzsi_name": "Buckler",
        "hero_pajzsi_role": "Shield Bearer",
        "hero_pajzsi_desc": "Cannot jump — front shield blocks; overhead (F/Z) glides, rides updrafts & steps for Flash.",
        "item_key_gold": "Gold Key",
        "item_key_blue": "Blue Key",
        "item_key_red": "Red Key",
        "item_key_green": "Green Key",
        "item_fish": "Fresh Fish (+1 HP)",
        "item_gem": "Secret Crystal",
        "msg_passed": "{src} passed {item} → {dst}",
        "msg_no_neighbor": "No other penguin close enough to pass an item!",
        "msg_no_item": "No item to pass!",
        "msg_healed": "{name} ate a fish (+1 HP)!",
        "msg_full_hp": "{name} is already at full HP!",
        "msg_no_food": "No fish in inventory!",
        "msg_door_unlocked": "Door unlocked ({item})!",
        "msg_switch_toggled": "Switch toggled!",
        "msg_switch_timed": "Timed switch active ({sec}s)!",
        "msg_wall_broken": "Flash smashed through the cracked wall!",
        "msg_grapple_lever": "Blade pulled the lever with the grappling hook!",
        "msg_shield_block": "Buckler blocked the projectile!",
        "msg_enemy_shield": "Shielded guard can only be hit from behind!",
        "msg_picked_up": "{name} picked up: {item}",
        "msg_checkpoint": "Checkpoint activated! (R: respawn here)",
        "msg_boss_defeated": "{boss} defeated! The exit gate is open!",
        "help_title": "Controls — Tuxo Vikings v0.3.0",
        "help_lines": (
            "Move: ← / → or A / D  (push crates by walking into them)\n"
            "Jump / Ladder / Swim: Space, ↑ / ↓ (W / S)\n"
            "Switch penguin: Tab, 1 / 2 / 3 or click HUD portrait\n"
            "Primary ability (F / Z / J): Flash dash | Blade sword | Buckler shield stance\n"
            "Secondary (G / X / K): Blade ranged ice-arrow\n"
            "Grapple / Switch (E / C / L): Blade grappling hook | Pull nearby lever\n"
            "Pass item: T  |  Eat fish (+1 HP): Q  |  Retry: R (Shift+R: full restart)\n"
            "Music: M  |  SFX: Shift+S  |  Help: F1  |  Menu: Esc"
        ),
        "music_label": "Music",
        "sfx_label": "SFX",
        "press_any_close": "Close: Esc / F1 / Click",
    },
}


class I18n:
    def __init__(self, lang: str = "hu") -> None:
        self.lang = lang if lang in STRINGS else "hu"

    def set_lang(self, lang: str) -> None:
        if lang in STRINGS:
            self.lang = lang

    def toggle(self) -> str:
        self.lang = "en" if self.lang == "hu" else "hu"
        return self.lang

    def t(self, _key: str, /, **kwargs: object) -> str:
        table = STRINGS.get(self.lang, STRINGS["hu"])
        text = table.get(_key, STRINGS["hu"].get(_key, _key))
        if kwargs:
            try:
                return text.format(**kwargs)
            except Exception:
                return text
        return text
