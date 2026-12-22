#!/bin/bash
# Use the installed user services to start the screen sharing portals.
systemctl --user start xdg-desktop-portal-hyprland.service xdg-desktop-portal.service
