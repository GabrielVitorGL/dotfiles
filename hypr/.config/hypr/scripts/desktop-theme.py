#!/usr/bin/env python3
"""Choose and apply the desktop palette for this Hyprland session."""

import argparse
from colorsys import rgb_to_hls
import fcntl
from dataclasses import dataclass
from datetime import date
from html import escape
import json
import os
from pathlib import Path
from random import choice
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from unicodedata import normalize


@dataclass(frozen=True)
class Palette:
    name: str
    gtk: str
    base: str
    surface: str
    raised: str
    text: str
    muted: str
    accent: str
    secondary: str
    success: str
    warning: str
    danger: str


PALETTES = {
    "azul": Palette("Midnight Blue", "blue", "#14151e", "#1f2530", "#2c3648",
                    "#e6ecfa", "#aebbd1", "#8db4fa", "#c5aff2", "#8bd7ba", "#f1cc8b", "#f9a5aa"),
    "petroleo": Palette("Petrol Blue", "teal", "#0c181b", "#14282c", "#234044",
                        "#e3f3f5", "#a6c8cd", "#73d9e4", "#aebdff", "#a5dfa3", "#f1cf92", "#ffa8a6"),
    "musgo": Palette("Moss Green", "green", "#0d2016", "#173423", "#234b31",
                     "#e9f4e6", "#b0c6ae", "#b0dd8b", "#91d5cf", "#8bdfad", "#f0cf87", "#ffaaa5"),
    "ametista": Palette("Amethyst", "purple", "#1b122b", "#2b1c45", "#472a5b",
                        "#f3eafb", "#c7b5d6", "#caa9ff", "#e6a5ed", "#9ddab7", "#f2cf93", "#ffa5b8"),
    "ambar": Palette("Amber", "orange", "#29210b", "#322b0b", "#49340f",
                     "#fff0d9", "#e1c59b", "#ffc15a", "#ffd98c", "#acd4a2", "#f5db9c", "#ff9b9b"),
    "ameixa": Palette("Rosy Plum", "pink", "#20141e", "#2c222e", "#473045",
                      "#fae9f2", "#d5b5c7", "#f6a9d2", "#cfb6ff", "#a0dbbd", "#f5ce93", "#ffa3a7"),
    "rodano": Palette("Last Light", "teal", "#081923", "#0f2835", "#183948",
                      "#fff0ee", "#b9ccda", "#ff8d82", "#64d2ed", "#7de3bd", "#ffcd83", "#ff9aa2"),
    "papel": Palette("Ink and Paper", "red", "#200d15", "#311520", "#471d2d",
                     "#f6e4e7", "#d3b4bc", "#ff869d", "#f5c7cd", "#a9d0b4", "#efbc82", "#ff9398"),
    "lunar": Palette("Lunar Silver", "slate", "#0c0c0c", "#1c1c1c", "#2d2d2d",
                     "#f6f6f6", "#bcbcbc", "#eeeeee", "#aebcca", "#9dd7bd", "#e5c998", "#ff938b"),
    "voyager": Palette("Voyager 77", "yellow", "#151414", "#211e1c", "#302923",
                       "#fff1d7", "#d0c4b5", "#ffc064", "#becfdf", "#a4db97", "#ffe088", "#ff939b"),
    "fosforo": Palette("Phosphor", "green", "#080f09", "#101a0f", "#19251a",
                       "#efffe5", "#b4c5ad", "#b6ff38", "#52eb93", "#9be245", "#ffd554", "#ff8585"),
    "arcade": Palette("Arcade Magenta", "purple", "#140f36", "#21194b", "#33265f",
                      "#f8eeff", "#cec0ef", "#f278ff", "#59eeff", "#86f6b8", "#ffda6c", "#ff8eb0"),
    "carina": Palette("Carina", "orange", "#1b1820", "#261b28", "#36283a",
                      "#fff1df", "#d5c1c7", "#ffa46d", "#d6b7ff", "#82e4b5", "#ffd07b", "#ff8d8d"),
    "microluz": Palette("Microlight", "purple", "#0c0c18", "#161626", "#252439",
                        "#f6f3ff", "#c3bfdf", "#e9ff43", "#c88bff", "#53f0c0", "#ffd858", "#ff879f"),
    "marte": Palette("Mars Pop", "red", "#210e0b", "#341710", "#482219",
                     "#fff0d7", "#e6bcae", "#ff825f", "#ffd837", "#83e2b7", "#ffe791", "#ff97a5"),
    "malaquita": Palette("Malachite", "teal", "#101918", "#172722", "#203731",
                         "#e0fff3", "#b2d2c5", "#37ffd2", "#b5f66e", "#63f5bf", "#ffdc75", "#ff9c93"),
}

HOLIDAY_PALETTES = {
    "christmas": Palette("Christmas", "green", "#101e19", "#172c24", "#233b31",
                         "#fff4e3", "#c5d8ca", "#ffce79", "#91e4b6", "#a7e6a2", "#ffda92", "#ffa3aa"),
    "new-year": Palette("New Year", "blue", "#12162c", "#1c2440", "#2a3351",
                         "#f7f2ff", "#c5cde6", "#ffdb8e", "#a7caff", "#a6e5d0", "#ffe59f", "#ffa6bd"),
    "easter": Palette("Easter", "purple", "#1e1428", "#2d2037", "#3b2a49",
                     "#fbf0ff", "#dbc9e5", "#d4b6ff", "#ffb9d6", "#aee1bf", "#fadc9b", "#ffa8ba"),
    "sao-joao": Palette("São João", "orange", "#221512", "#30201d", "#432b28",
                       "#fff2de", "#e2c8be", "#ffc46c", "#ffab96", "#b7dda5", "#ffdf94", "#ffa4ad"),
    "halloween": Palette("Halloween", "orange", "#1b1225", "#291b34", "#3c2848",
                         "#fff0e2", "#dcc8e6", "#ffac62", "#d8b5ff", "#bde7a2", "#ffdb8e", "#ffa3b2"),
}
ALL_PALETTES = PALETTES | HOLIDAY_PALETTES
FIXED_HOLIDAYS = {(1, 1): "new-year", (6, 24): "sao-joao",
                  (10, 31): "halloween", (12, 25): "christmas"}

WALLPAPER_FORMATS = {"ambar": "png", "arcade": "png"}
SEARCH_ALIASES = {
    "azul": "Azul Noturno",
    "petroleo": "Azul Petróleo",
    "musgo": "Verde Musgo",
    "ametista": "Ametista",
    "ambar": "Âmbar",
    "ameixa": "Rosa Ameixa",
    "rodano": "Última Luz",
    "papel": "Tinta e Papel",
    "lunar": "Prata Lunar",
    "fosforo": "Fósforo",
    "microluz": "Microluz",
    "marte": "Marte Pop",
    "malaquita": "Malaquita",
}

CONFIG = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
STATE = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "desktop-theme"
DATA = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
CURRENT = STATE / "current"
RANDOM_ON_BOOT = STATE / "random-on-boot"
REGULAR_THEME = STATE / "regular-theme"
BOOT_ID = Path("/proc/sys/kernel/random/boot_id")
ORIGINAL_WALLPAPER = CONFIG / "hypr/wallpapers/night.jpg"
WALLPAPERS = DATA / "wallpapers/desktop-themes"
BUNDLED_WALLPAPERS = ORIGINAL_WALLPAPER.parent / "desktop-themes"
FASTFETCH_LOGO = CONFIG / "fastfetch/images/blue.png"
LINKS = {
    "waybar/desktop-theme.css": "waybar.css",
    "waybar/desktop-theme.json": "waybar.json",
    "rofi/desktop-theme.rasi": "rofi.rasi",
    "kitty/desktop-theme.conf": "kitty.conf",
    "dunst/dunstrc.d/90-desktop-theme.conf": "dunst.conf",
    "hypr/desktop-theme-border": "border",
}


def luminance(color):
    rgb = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
    return sum(value * weight for value, weight in zip(linear, (0.2126, 0.7152, 0.0722)))


def minimum_contrast(palette):
    dark = [luminance(color) for color in (palette.base, palette.surface, palette.raised)]
    light = [luminance(color) for color in (
        palette.text, palette.muted, palette.accent, palette.secondary,
        palette.success, palette.warning, palette.danger,
    )]
    return (min(light) + 0.05) / (max(dark) + 0.05)


def render(p):
    waybar = "".join(
        f"@define-color desktop_{role} {color};\n"
        for role, color in vars(p).items() if color.startswith("#")
    )
    clock = {
        "format": f'<span foreground="{p.danger}"></span> {{:%H:%M}}',
        "format-alt": f'<span foreground="{p.danger}"></span> {{:%a %b %d}}',
    }
    rofi = f"""* {{
    background:     {p.base};
    background-alt: {p.surface};
    foreground:     {p.text};
    selected:       {p.accent};
    active:         {p.secondary};
    urgent:         {p.danger};
    muted:          {p.muted};
}}
"""
    ansi = (p.raised, p.danger, p.success, p.warning, p.accent, p.secondary,
            "#a0dbea", p.text)
    bright = (p.muted, *(blend_with_text(color, p.text) for color in ansi[1:7]), p.text)
    kitty = f"""background {p.base}
foreground {p.text}
cursor {p.accent}
cursor_text_color {p.base}
selection_background {p.accent}
selection_foreground {p.base}
url_color {p.secondary}
active_border_color {p.accent}
inactive_border_color {p.raised}
bell_border_color {p.warning}
active_tab_foreground {p.base}
active_tab_background {p.accent}
inactive_tab_foreground {p.muted}
inactive_tab_background {p.surface}
tab_bar_background {p.base}
color110 {p.accent}
color111 {p.accent}
"""
    kitty += "".join(f"color{i} {color}\n" for i, color in enumerate(ansi + bright))
    dunst = ""
    for urgency, color in (("low", p.secondary), ("normal", p.accent), ("critical", p.danger)):
        dunst += f"""[urgency_{urgency}]
    background = "{p.surface}"
    foreground = "{p.text}"
    frame_color = "{color}"
    highlight = "{color}"

"""
    return {"waybar.css": waybar, "waybar.json": json.dumps({"clock": clock}, indent=2) + "\n",
            "rofi.rasi": rofi, "kitty.conf": kitty,
            "dunst.conf": dunst, "border": f"ff{p.accent[1:]}\n66{p.muted[1:]}\n"}


def blend_with_text(color, text):
    channels = [round((3 * int(color[i:i + 2], 16) + int(text[i:i + 2], 16)) / 4)
                for i in (1, 3, 5)]
    return "#" + "".join(f"{channel:02x}" for channel in channels)


def render_fastfetch_logo(palette, bundle, magick):
    output = bundle / "fastfetch-logo.png"
    if palette is PALETTES["azul"]:
        shutil.copyfile(FASTFETCH_LOGO, output)
        return

    rgb = bytes.fromhex(palette.accent[1:])
    hue, _, saturation = rgb_to_hls(*(channel / 255 for channel in rgb))
    saturation_percent = 100
    if saturation < 0.05:
        rgb = bytes.fromhex(palette.secondary[1:])
        hue, _, _ = rgb_to_hls(*(channel / 255 for channel in rgb))
        saturation_percent = 30

    # The original illustration's blue is centered around 215 degrees.
    hue_delta = (hue * 360 - 215 + 180) % 360 - 180
    hue_percent = 100 + hue_delta / 1.8
    subprocess.run([
        magick, str(FASTFETCH_LOGO), "-set", "option:modulate:colorspace", "HSL",
        "-modulate", f"100,{saturation_percent},{hue_percent:.5f}", str(output),
    ], check=True)


def active_theme():
    try:
        key = (CURRENT / "name").read_text().strip()
    except FileNotFoundError:
        return "azul"
    return key if key in ALL_PALETTES else "azul"


def regular_theme():
    try:
        key = REGULAR_THEME.read_text().strip()
    except FileNotFoundError:
        key = active_theme()
    return key if key in PALETTES else "azul"


def choose():
    active = active_theme()
    holiday_active = active in HOLIDAY_PALETTES
    selected = regular_theme() if holiday_active else active
    selected_marker = "  (after holiday)" if holiday_active else "  (active)"
    keys = ["random-on-boot", *PALETTES]
    status = "On" if RANDOM_ON_BOOT.is_file() else "Off"
    rows = [f"Randomize on boot  ({status})"]
    for key, palette in PALETTES.items():
        swatches = "".join(
            f'<span background="{color}">\u00a0\u00a0</span>'
            for color in (palette.raised, palette.accent, palette.secondary, palette.text)
        )
        marker = selected_marker if key == selected else ""
        alias = SEARCH_ALIASES.get(key, palette.name)
        plain_alias = normalize("NFKD", alias).encode("ascii", "ignore").decode("ascii")
        search = f"{palette.name} {alias} {plain_alias}"
        display = f"{swatches}   {escape(palette.name)}{marker}"
        rows.append(f"{search}\0display\x1f{display}")

    command = ["rofi", "-dmenu", "-i", "-no-case-smart", "-normalize-match",
               "-no-show-icons", "-no-custom", "-markup-rows", "-format", "i",
               "-selected-row", str(keys.index(selected)),
               "-theme-str", f"""window {{ width: 470px; border: 1px; }}
mainbox {{ padding: 20px; }}
listview {{ lines: {len(rows)}; scrollbar: false; }}
element {{ padding: 8px 10px; }}
textbox-prompt-colon {{ str: "Themes"; padding: 5px 8px 5px 0; }}
entry {{ placeholder: "Search themes…"; placeholder-color: @muted; }}
"""]
    if holiday_active:
        command.extend(["-mesg", f"Holiday theme today: {escape(ALL_PALETTES[active].name)}"])
    result = subprocess.run(command, input="\n".join(rows), text=True, stdout=subprocess.PIPE)
    if result.returncode == 1:
        return None
    result.check_returncode()
    return keys[int(result.stdout)]


def process_ids(name):
    result = subprocess.run(["pgrep", "-u", str(os.getuid()), "-x", name],
                            text=True, capture_output=True)
    if result.returncode != 1:
        result.check_returncode()
    return [int(pid) for pid in result.stdout.split()]


def apply_wallpaper(key):
    filenames = {name: f"{name}.{WALLPAPER_FORMATS.get(name, 'jpg')}" for name in ALL_PALETTES if name != "azul"}
    directories = (WALLPAPERS, BUNDLED_WALLPAPERS)
    path = ORIGINAL_WALLPAPER
    if key in filenames:
        candidates = (directory / filenames[key] for directory in directories)
        path = next((candidate for candidate in candidates if candidate.is_file()), path)
    args = ["-o", "*", "-i", str(path), "-m", "fill"]
    managed_paths = {str(ORIGINAL_WALLPAPER)}
    managed_paths.update(str(directory / filename) for directory in directories for filename in filenames.values())
    managed_paths.update(str(WALLPAPERS / f"{name}.jpg") for name in WALLPAPER_FORMATS)
    display = os.fsencode("WAYLAND_DISPLAY=" + os.environ["WAYLAND_DISPLAY"])
    previous = []
    for pid in process_ids("swaybg"):
        proc = Path("/proc") / str(pid)
        try:
            cmdline = (proc / "cmdline").read_bytes().rstrip(b"\0").split(b"\0")
            argv = list(map(os.fsdecode, cmdline[1:]))
            if len(argv) < 6 or argv[:3] != ["-o", "*", "-i"] or argv[3] not in managed_paths:
                continue
            if display not in (proc / "environ").read_bytes().split(b"\0"):
                continue
        except (FileNotFoundError, ProcessLookupError):
            continue
        if argv == args:
            return
        previous.append(pid)

    process = subprocess.Popen(["swaybg", *args], stdin=subprocess.DEVNULL,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               start_new_session=True)
    try:
        for _ in range(25):
            if process.poll() is not None:
                raise RuntimeError(f"Could not open wallpaper {path.name}")
            outputs = json.loads(subprocess.check_output(["hyprctl", "-j", "layers"]))
            if any(layer["pid"] == process.pid for output in outputs.values()
                   for layers in output["levels"].values() for layer in layers):
                break
            time.sleep(0.08)
        else:
            raise RuntimeError(f"Hyprland did not display wallpaper {path.name}")
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError):
        process.terminate()
        process.wait()
        raise

    for pid in previous:
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass


def refresh(palette, *, startup=False):
    active, inactive = (CURRENT / "border").read_text().splitlines()
    lua = ("hl.config({ general = { col = { "
           f"active_border = 0x{active}, inactive_border = 0x{inactive}"
           " } } })")
    subprocess.run(["hyprctl", "eval", lua], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.gnome.desktop.interface", "accent-color", palette.gtk],
                   check=True)
    if startup:
        return
    subprocess.run(["dunstctl", "reload"], check=True, stdout=subprocess.DEVNULL)
    for process, sig in (("waybar", signal.SIGUSR2), ("kitty", signal.SIGUSR1)):
        for pid in process_ids(process):
            try:
                os.kill(pid, sig)
            except ProcessLookupError:
                pass


def apply(key, *, startup=False):
    palette = ALL_PALETTES[key]
    if minimum_contrast(palette) < 4.5:
        raise ValueError(f"Insufficient contrast in {palette.name}")

    for relative, filename in LINKS.items():
        path = CONFIG / relative
        target = CURRENT / filename
        if path.is_symlink() and path.readlink() == target:
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.symlink_to(target)

    previous = CURRENT.resolve() if CURRENT.is_symlink() else None
    with tempfile.TemporaryDirectory(prefix="update-", dir=STATE) as temporary:
        bundle = Path(temporary) / "palette"
        bundle.mkdir()
        for filename, content in render(palette).items():
            (bundle / filename).write_text(content)
        magick = shutil.which("magick")
        if magick and FASTFETCH_LOGO.is_file():
            render_fastfetch_logo(palette, bundle, magick)
        (bundle / "name").write_text(key + "\n")
        generation = STATE / Path(temporary).name.replace("update-", "palette-", 1)
        bundle.rename(generation)
        pending = Path(temporary) / "current"
        pending.symlink_to(generation.name)
        pending.replace(CURRENT)
    refresh(palette, startup=startup)
    apply_wallpaper(key)
    if previous and previous.parent == STATE and previous.name.startswith("palette-"):
        shutil.rmtree(previous)


def write_state(path, value):
    with tempfile.TemporaryDirectory(prefix="state-", dir=STATE) as temporary:
        pending = Path(temporary) / path.name
        pending.write_text(value + "\n")
        pending.replace(path)


def easter_sunday(year):
    # Gregorian computus (Meeus/Jones/Butcher).
    century, year_in_century = divmod(year, 100)
    golden_number = year % 19
    leap_centuries, century_remainder = divmod(century, 4)
    correction = (century - (century + 8) // 25 + 1) // 3
    epact = (19 * golden_number + century - leap_centuries - correction + 15) % 30
    leap_years, year_remainder = divmod(year_in_century, 4)
    weekday = (32 + 2 * century_remainder + 2 * leap_years - epact - year_remainder) % 7
    lunar_correction = (golden_number + 11 * epact + 22 * weekday) // 451
    month, day_offset = divmod(epact + weekday - 7 * lunar_correction + 114, 31)
    return date(year, month, day_offset + 1)


def holiday_theme(today):
    return FIXED_HOLIDAYS.get((today.month, today.day)) or (
        "easter" if today == easter_sunday(today.year) else None
    )


def sync_holiday(today, *, startup=False):
    active = active_theme()
    holiday = holiday_theme(today)
    if holiday:
        if active in PALETTES and not REGULAR_THEME.is_file():
            write_state(REGULAR_THEME, active)
        if startup and RANDOM_ON_BOOT.is_file():
            write_state(RANDOM_ON_BOOT, BOOT_ID.read_text().strip())
        if active != holiday:
            apply(holiday, startup=startup)
        elif startup:
            apply_wallpaper(holiday)
        return True
    if active in HOLIDAY_PALETTES or REGULAR_THEME.is_file():
        apply(regular_theme(), startup=startup)
        REGULAR_THEME.unlink(missing_ok=True)
        if startup and RANDOM_ON_BOOT.is_file():
            write_state(RANDOM_ON_BOOT, BOOT_ID.read_text().strip())
        return True
    return False


def watch_holidays():
    instance = Path(os.environ["XDG_RUNTIME_DIR"]) / "hypr" / os.environ["HYPRLAND_INSTANCE_SIGNATURE"]
    with (instance / "desktop-theme-calendar.lock").open("w") as watcher:
        try:
            fcntl.flock(watcher, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
        while (instance / ".socket.sock").is_socket():
            try:
                with (STATE / "lock").open("w") as lock:
                    fcntl.flock(lock, fcntl.LOCK_EX)
                    sync_holiday(date.today())
            except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
                print(f"Could not update the holiday theme: {error}", file=sys.stderr)
            time.sleep(15)


def restore_at_startup():
    if sync_holiday(date.today(), startup=True):
        return
    active = active_theme()
    if RANDOM_ON_BOOT.is_file():
        boot_id = BOOT_ID.read_text().strip()
        if RANDOM_ON_BOOT.read_text().strip() != boot_id:
            key = choice([key for key in PALETTES if key != active])
            apply(key, startup=True)
            write_state(RANDOM_ON_BOOT, boot_id)
            return
    logo_missing = (FASTFETCH_LOGO.is_file() and shutil.which("magick")
                    and not (CURRENT / "fastfetch-logo.png").is_file())
    if logo_missing or not all((CONFIG / relative).is_file() for relative in LINKS):
        apply(active, startup=True)
        return
    apply_wallpaper(active)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", choices=PALETTES)
    mode.add_argument("--startup", action="store_true", help="restore or randomize the theme at startup")
    mode.add_argument("--watch-holidays", action="store_true", help="apply holiday themes when the date changes")
    mode.add_argument("--wallpaper", action="store_true", help="restore the selected wallpaper")
    mode.add_argument("--check", action="store_true", help="check contrast for all palettes")
    args = parser.parse_args()
    if args.check:
        for palette in ALL_PALETTES.values():
            ratio = minimum_contrast(palette)
            print(f"{palette.name}: {ratio:.2f}:1")
            if ratio < 4.5:
                raise SystemExit(1)
        return

    interactive = not (args.apply or args.wallpaper or args.startup or args.watch_holidays)
    try:
        key = choose() if interactive else args.apply
        if interactive and key is None:
            return
        STATE.mkdir(parents=True, exist_ok=True)
        if args.watch_holidays:
            watch_holidays()
            return
        with (STATE / "lock").open("w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            today = date.today()
            if args.startup:
                restore_at_startup()
            elif args.wallpaper:
                apply_wallpaper(active_theme())
            elif key == "random-on-boot":
                if RANDOM_ON_BOOT.is_file():
                    RANDOM_ON_BOOT.unlink()
                    message = "Randomize on boot is off."
                else:
                    write_state(RANDOM_ON_BOOT, BOOT_ID.read_text().strip())
                    message = "Randomize on boot is on. The next boot will use a different theme."
                subprocess.run(["notify-send", "Desktop Themes", message], check=False)
            elif holiday_theme(today):
                write_state(REGULAR_THEME, key)
                sync_holiday(today)
                if interactive:
                    subprocess.run(["notify-send", "Desktop Themes",
                                    f"{PALETTES[key].name} will be used after today's holiday."], check=False)
            else:
                REGULAR_THEME.unlink(missing_ok=True)
                apply(key)
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        if interactive:
            subprocess.run(["notify-send", "Desktop Themes", str(error)], check=False)
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
