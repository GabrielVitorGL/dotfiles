#!/usr/bin/env bash

interface=${1:?Informe a interface Ethernet}
export LC_ALL=C

if nmcli --wait 5 networking connectivity check >/dev/null 2>&1; then
    connectivity_checked=true
else
    connectivity_checked=false
fi

if ! details=$(nmcli --escape no --get-values GENERAL.CONNECTION,GENERAL.IP4-CONNECTIVITY,GENERAL.IP6-CONNECTIVITY device show "$interface" 2>/dev/null); then
    notify-send --app-name=Waybar 'Rede cabeada' 'Não foi possível consultar a conexão.'
    exit 0
fi

mapfile -t fields <<< "$details"
connection=${fields[0]}
ipv4=${fields[1]%% *}
ipv6=${fields[2]%% *}

if [[ -z $connection || $connection == -- ]]; then
    connection='Rede cabeada'
    status='Desconectada'
elif [[ $connectivity_checked == false ]]; then
    status='Não foi possível verificar o acesso à internet'
else
    case "$ipv4:$ipv6" in
        4:*|*:4) status='Com acesso à internet' ;;
        2:*|*:2) status='A rede exige login para acessar a internet' ;;
        3:*|*:3|1:1) status='Sem acesso à internet' ;;
        *) status='Não foi possível verificar o acesso à internet' ;;
    esac
fi

notify-send --app-name=Waybar -- "$connection" "$status"
