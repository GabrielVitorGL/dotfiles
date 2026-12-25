-- Personal configuration migrated from hyprland.conf for Hyprland 0.57.
-- The old .conf files are preserved as a reference; edit these Lua files now.
hl.env("LIBVA_DRIVER_NAME", "nvidia")
hl.env("XDG_SESSION_TYPE", "wayland")
hl.env("__GLX_VENDOR_LIBRARY_NAME", "nvidia")
hl.env("XDG_CURRENT_DESKTOP", "Hyprland")
hl.env("XDG_SESSION_DESKTOP", "Hyprland")
hl.env("QT_QPA_PLATFORM", "wayland;xcb")
hl.env("QT_WAYLAND_DISABLE_WINDOWDECORATION", "1")
hl.env("GTK_THEME", "Adwaita:dark")

local config_home = os.getenv("XDG_CONFIG_HOME") or (os.getenv("HOME") .. "/.config")
local theme_border = { active_border = 0xff5e81ac, inactive_border = 0x66333333 }
local theme_file = io.open(config_home .. "/hypr/desktop-theme-border", "r")
if theme_file then
    theme_border.active_border = tonumber(theme_file:read("*l") or "", 16) or theme_border.active_border
    theme_border.inactive_border = tonumber(theme_file:read("*l") or "", 16) or theme_border.inactive_border
    theme_file:close()
end

hl.config({
    cursor = { no_hardware_cursors = true },
    input = {
        kb_layout = "br",
        follow_mouse = 1,
        touchpad = { natural_scroll = false },
        sensitivity = 1.0,
        force_no_accel = true,
    },
    general = {
        layout = "dwindle",
        gaps_in = 5,
        gaps_out = 10,
        border_size = 2,
        col = theme_border,
    },
    decoration = {
        rounding = 18,
        inactive_opacity = 0.9,
        blur = { enabled = true, size = 5, passes = 2, new_optimizations = true },
        shadow = {
            enabled = true,
            range = 15,
            render_power = 3,
            color = "rgba(00000050)",
            color_inactive = "rgba(00000050)",
        },
    },
    animations = { enabled = true },
    layers = { allow_new_top_layers_over_existing_fullscreen = false },
    dwindle = { force_split = 0 },
    master = { new_on_top = true },
    misc = {
        disable_hyprland_logo = true,
        disable_splash_rendering = true,
        mouse_move_enables_dpms = true,
    },
    debug = { vfr = false },
})

hl.monitor({ ["output"] = "HDMI-A-1", ["mode"] = "1920x1080@60", ["position"] = "0x0", ["scale"] = 1.0 })
hl.monitor({ ["output"] = "DP-6", ["mode"] = "2560x1440@165", ["position"] = "1920x0", ["scale"] = 1.0, ["vrr"] = 2 })
hl.monitor({ ["output"] = "DP-1", ["mode"] = "1920x1080@144", ["position"] = "4480x0", ["scale"] = 1.0 })
hl.workspace_rule({ ["workspace"] = "1", ["monitor"] = "HDMI-A-1" })
hl.workspace_rule({ ["workspace"] = "2", ["monitor"] = "DP-6" })
hl.workspace_rule({ ["workspace"] = "3", ["monitor"] = "DP-1" })

hl.device({ ["name"] = "epic mouse V1", ["sensitivity"] = -0.5 })

hl.layer_rule({ ["name"] = "blur-waybar", ["match"] = { ["namespace"] = "waybar" }, ["blur"] = true })
hl.layer_rule({ ["name"] = "blur-lockscreen", ["match"] = { ["namespace"] = "lockscreen" }, ["blur"] = true })
hl.curve("overshot", { type = "bezier", points = { {0.13, 0.99}, {0.29, 1.1} } })
hl.animation({ ["leaf"] = "windows", ["enabled"] = true, ["speed"] = 4.0, ["bezier"] = "overshot", ["style"] = "popin" })
hl.animation({ ["leaf"] = "fade", ["enabled"] = true, ["speed"] = 10.0, ["bezier"] = "default" })
hl.animation({ ["leaf"] = "workspaces", ["enabled"] = true, ["speed"] = 6.0, ["bezier"] = "overshot", ["style"] = "slide" })
hl.animation({ ["leaf"] = "border", ["enabled"] = true, ["speed"] = 10.0, ["bezier"] = "default" })

hl.window_rule({ ["name"] = "windowrule-1", ["float"] = true, ["match"] = { ["class"] = "^(Rofi)$" } })
hl.window_rule({ ["name"] = "windowrule-2", ["float"] = true, ["match"] = { ["class"] = "^(pavucontrol)$" } })
hl.window_rule({ ["name"] = "windowrule-3", ["float"] = true, ["match"] = { ["class"] = "^()$", ["title"] = "^(Picture in picture)$" } })
hl.window_rule({ ["name"] = "windowrule-4", ["float"] = true, ["match"] = { ["class"] = "^(brave.*)$", ["title"] = "^(Save File)$" } })
hl.window_rule({ ["name"] = "windowrule-5", ["float"] = true, ["match"] = { ["class"] = "^(brave.*)$", ["title"] = "^(Open File)$" } })
hl.window_rule({ ["name"] = "windowrule-6", ["float"] = true, ["match"] = { ["class"] = "^(LibreWolf)$", ["title"] = "^(Picture-in-Picture)$" } })
hl.window_rule({ ["name"] = "windowrule-7", ["float"] = true, ["match"] = { ["class"] = "^(blueman-manager)$" } })
hl.window_rule({ ["name"] = "windowrule-8", ["float"] = true, ["match"] = { ["class"] = "^(org.twosheds.iwgtk)$" } })
hl.window_rule({ ["name"] = "windowrule-9", ["float"] = true, ["match"] = { ["class"] = "^(blueberry.py)$" } })
hl.window_rule({ ["name"] = "windowrule-10", ["float"] = true, ["match"] = { ["class"] = "^(xdg-desktop-portal-gtk)$" } })
hl.window_rule({ ["name"] = "windowrule-11", ["float"] = true, ["match"] = { ["class"] = "^(geeqie)$" } })
hl.window_rule({ ["name"] = "windowrule-12", ["opacity"] = "0.0 override", ["no_anim"] = true, ["no_initial_focus"] = true, ["max_size"] = "1 1", ["no_blur"] = true, ["match"] = { ["class"] = "^(xwaylandvideobridge)$" } })
hl.window_rule({ ["name"] = "nautilus-opacity", ["opacity"] = 0.85, ["match"] = { ["class"] = "^(org.gnome.Nautilus)$" } })
hl.window_rule({ ["name"] = "discord-opacity", ["opacity"] = 0.9, ["match"] = { ["class"] = "^(discord)$" } })
hl.window_rule({ ["name"] = "vscodium-opacity", ["opacity"] = 0.9, ["match"] = { ["class"] = "^(codium)$" } })
hl.window_rule({ ["name"] = "obsidian-opacity", ["opacity"] = 0.88, ["match"] = { ["class"] = "^(obsidian)$" } })
hl.window_rule({ ["name"] = "code-opacity", ["opacity"] = 0.8, ["match"] = { ["class"] = "^(code.*)$" } })
hl.window_rule({ ["name"] = "spotify-opacity", ["opacity"] = 0.8, ["match"] = { ["class"] = "^(Spotify)$" } })
hl.window_rule({ ["name"] = "librewolf-tile", ["opacity"] = 0.95, ["match"] = { ["class"] = "^(librewolf|LibreWolf)$" } })
hl.window_rule({ ["name"] = "neovim-tile", ["opacity"] = 0.95, ["match"] = { ["class"] = "^(neovim)$" } })
hl.window_rule({ ["name"] = "kitty", ["opacity"] = 0.83, ["match"] = { ["class"] = "^(kitty)$" } })
hl.window_rule({ ["name"] = "zzz-fullscreen", ["fullscreen"] = true, ["match"] = { ["class"] = "^(steam_app_4162040)$", ["title"] = "^(ZenlessZoneZero)$" } })

dofile(config_home .. "/hypr/keybindings.lua")

hl.on("hyprland.start", function()
    local themes = 'python3 "${XDG_CONFIG_HOME:-$HOME/.config}/hypr/scripts/desktop-theme.py"'
    hl.exec_cmd(themes .. ' --startup; ' .. themes .. ' --watch-holidays & waybar & exec dunst')
    hl.exec_cmd("dbus-update-activation-environment --systemd WAYLAND_DISPLAY XDG_CURRENT_DESKTOP")
    hl.exec_cmd("fcitx5 -D")
    hl.exec_cmd("blueman-applet")
    hl.exec_cmd("systemctl --user import-environment WAYLAND_DISPLAY XDG_CURRENT_DESKTOP")
    hl.exec_cmd("~/.config/hypr/scripts/screensharing.sh")
    hl.exec_cmd("systemctl --user start hyprpolkitagent")
    hl.exec_cmd("/usr/lib/pam_kwallet_init")
    hl.exec_cmd("wl-paste --type text --watch cliphist store")
    hl.exec_cmd("wl-paste --type image --watch cliphist store")
    hl.exec_cmd('[ ! -x "${XDG_CONFIG_HOME:-$HOME/.config}/hypr/init_session.sh" ] || "${XDG_CONFIG_HOME:-$HOME/.config}/hypr/init_session.sh"')
    hl.exec_cmd("wl-gammarelay-rs")
end)
