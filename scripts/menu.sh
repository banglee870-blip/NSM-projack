#!/usr/bin/env bash
# ~/nsm_projack/scripts/menu.sh
# NSM Projack Main Menu (fixed)

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BANNER="${PROJECT_ROOT}/scripts/banner.sh"
LIVE_PY="${PROJECT_ROOT}/scripts/live_capture.py"
ANALYSIS_PY="${PROJECT_ROOT}/scripts/capture_analysis.py"
DASHBOARD_PY="${PROJECT_ROOT}/scripts/dashboard.py"
LOG_DIR="${PROJECT_ROOT}/logs"
PCAP_DIR="${PROJECT_ROOT}/pcap"
VENV_PY="${PROJECT_ROOT}/venv/bin/python3"

# create required dirs if missing
mkdir -p "$LOG_DIR" "$PCAP_DIR"

GREEN="\033[38;5;82m"
CYAN="\033[38;5;51m"
RESET="\033[0m"
BOLD="\033[1m"

center() {
  local text="$1"
  local cols
  cols=$(tput cols 2>/dev/null || echo 80)
  # printf with field width: position right-side so text centered
  printf "%*s\n" $(( (cols + ${#text}) / 2 )) "$text"
}

show_banner() {
  if [ -f "$BANNER" ]; then
    # call banner (itself prints centered lines)
    bash "$BANNER"
    return
  fi
  # fallback minimal banner:
  echo
  center "${GREEN}${BOLD}NSM PROJACK${RESET}"
  center "Network Security Monitoring Project"
  echo
}

pause() {
  read -r -p "Press Enter to return to menu..."
}

run_python() {
  local script="$1"
  if [ ! -f "$script" ]; then
    echo "Script not found: $script"
    return 1
  fi
  if [ -x "$VENV_PY" ]; then
    sudo "$VENV_PY" "$script"
  else
    sudo python3 "$script"
  fi
}

show_menu() {
  clear
  show_banner
  echo
  center "+------------------------------------------------------------+"
  center "|                       NSM PROJACK MENU                     |"
  center "+------------------------------------------------------------+"
  center "|  [ 1 ] Live Capture (10s)                                  |"
  center "|  [ 2 ] View Logs                                           |"
  center "|  [ 3 ] Dashboard (Web)                                     |"
  center "|  [ 4 ] Threat Intel (coming soon)                          |"
  center "|  [ 5 ] Exit                                                |"
  center "+------------------------------------------------------------+"
  echo
  printf "%*s" $(( ( $(tput cols 2>/dev/null || echo 80) - 24 ) / 2 )) ""    # little left padding
  printf "Select option [1-5]: "
}

main_menu() {
  while true; do
    show_menu
    read -r choice
    case "$choice" in
      1)
        echo
        echo "Starting Live Capture..."
        run_python "$LIVE_PY" || true
        pause
        ;;
      2)
        echo
        if [ -d "$LOG_DIR" ]; then
          echo "Available logs:"
          ls -1t "$LOG_DIR"
          read -r -p "View which file? (leave empty = latest): " lf
          [ -z "$lf" ] && lf="$(ls -1t "$LOG_DIR" | head -n1 || true)"
          if [ -n "$lf" ] && [ -f "$LOG_DIR/$lf" ]; then
            less "$LOG_DIR/$lf"
          else
            echo "File not found."
            sleep 1
          fi
        else
          echo "No logs directory found at $LOG_DIR"
          sleep 1
        fi
        pause
        ;;
      3)
        echo
        if [ -f "$DASHBOARD_PY" ]; then
          echo "Starting dashboard in background..."
          if [ -x "$VENV_PY" ]; then
            (cd "$PROJECT_ROOT" && "$VENV_PY" "$DASHBOARD_PY" >/dev/null 2>&1 &)
          else
            (cd "$PROJECT_ROOT" && python3 "$DASHBOARD_PY" >/dev/null 2>&1 &)
          fi
          command -v xdg-open >/dev/null 2>&1 && xdg-open "http://127.0.0.1:5000" >/dev/null 2>&1 || true
          echo "Dashboard started at http://127.0.0.1:5000"
        else
          echo "Dashboard script not found: $DASHBOARD_PY"
        fi
        pause
        ;;
      4)
        echo
        echo "Threat Intel module coming soon."
        pause
        ;;
      5)
        echo
        echo "Goodbye — NSM Projack"
        exit 0
        ;;
      *)
        echo "Invalid option."
        sleep 1
        ;;
    esac
  done
}

# run only when script invoked (not sourced)
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
  main_menu
fi

