#
# ~/.bashrc
#

# If not running interactively, don't do anything
[[ $- != *i* ]] && return

alias ls='ls --color=auto'
alias grep='grep --color=auto'
PS1='[\u@\h \W]\$ '

# Created by `pipx` on 2026-05-01 15:12:48
export PATH="$PATH:/home/gabri/.local/bin"
export PATH="$PATH:$(go env GOPATH)/bin"

# customization
PS1='\[\e[38;5;111m\]❯\[\e[38;5;110m\] \w\[\e[0m\] '

# Read the active theme's Fastfetch logo each time it is drawn.
fastfetch() {
    local logo="${XDG_STATE_HOME:-$HOME/.local/state}/desktop-theme/current/fastfetch-logo.png"
    if [[ -r "$logo" ]]; then
        command fastfetch --logo "$logo" --logo-cache false "$@"
    else
        command fastfetch "$@"
    fi
}

# fastfetch on startup
fastfetch
