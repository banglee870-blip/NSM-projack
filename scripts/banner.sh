#!/usr/bin/env bash
# NSM Projack Banner (Centered Clean Version)

GREEN="\033[38;5;82m"
CYAN="\033[38;5;51m"
RESET="\033[0m"
BOLD="\033[1m"

center() {
    term_width=$(tput cols)
    text="$1"
    printf "%*s\n" $(( ( ${#text} + term_width ) / 2 )) "$text"
}

#LINE="──────────────────────────────────────────────"

echo -e "${GREEN}${BOLD}"
center "$LINE"
center " _   _ ____  __  __   ____            _            _    "
center "| \ | / ___||  \/  | |  _ \ _ __ ___ (_) __ _  ___| | __"
center "|  \| \___ \| |\/| | | |_) | '__/ _ \| |/ _\` |/ __| |/ /"
center "| |\  |___) | |  | | |  __/| | | (_) | | (_| | (__|   < "
center "|_| \_|____/|_|  |_| |_|   |_|  \___// |\__,_|\___|_|\_\\"
center "                                   |__/                 "
center "$LINE"
echo -e "${CYAN}${BOLD}"
center "Network Security Monitoring Project"
center "Monitoring · Detection · Response"
center "$LINE"
center "Site   : https://github.com/NSM-Projack"
center "Version: v1.0"
center "Bang Lee"
center "$LINE"
echo -e "${RESET}"

