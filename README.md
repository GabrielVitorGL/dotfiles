# Dotfiles

The desktop configuration uses Hyprland 0.57's Lua configuration. It includes
Waybar, Dunst, Kitty, Rofi and a selector for 16 coordinated desktop themes.

Install the packages for your setup from `setup/`. The desktop theme selector
uses Python 3, Rofi, swaybg, Waybar, Dunst, Kitty, `gsettings` and `notify-send`.
The Waybar Ethernet status widget also uses NetworkManager.

From a clone in `~/dotfiles`, use GNU Stow to link the desktop configuration
into your home directory.

```sh
cd ~/dotfiles
stow hypr waybar dunst rofi kitty fastfetch bash fonts
```

The first Hyprland session creates the generated theme files. Press
**Super + Alt + T** to choose a theme or toggle **Randomize on boot**.
The search accepts uppercase and lowercase queries, including the original
Portuguese theme names.

Holiday themes override the regular theme on New Year's Day (January 1),
Easter Sunday, São João (June 24), Halloween (October 31) and Christmas
(December 25). Hyprland checks the local date at startup and while you
are logged in. A regular theme chosen during a holiday takes effect
after the holiday ends. Holiday themes are excluded from the boot shuffle.

Kitty uses the active theme accent for the Bash prompt. With ImageMagick
installed, the selector recolors the Fastfetch logo. Open a terminal or run
`fastfetch` in a shell that has loaded the repository's Bash configuration
to display the updated image.

The monitor layout and notification output use `DP-6`, `DP-1` and `HDMI-A-1`.
The Ethernet widget uses `enp7s0`. Update the Hyprland, Dunst and Waybar
configuration if your outputs or wired interface have other names.

## Wallpapers

The regular and holiday wallpapers ship with the Hyprland configuration. To override a theme's
wallpaper locally, place an image with the same filename under
`${XDG_DATA_HOME:-$HOME/.local/share}/wallpapers/desktop-themes/`.
