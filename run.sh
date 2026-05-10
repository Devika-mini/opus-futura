#!/usr/bin/env bash
set -euo pipefail

# ---- Doctor checks ----
if ! command -v python3 &>/dev/null; then
    echo "Error: python3 is not installed. Please install Python 3.10+ first."
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if [ ! -f requirements.txt ]; then
    echo "Error: requirements.txt not found. Please ensure you are in the project root."
    exit 1
fi

# ---- Virtual environment ----
if [ ! -d env ]; then
    echo "Creating virtual environment..."
    python3 -m venv env
fi

source env/bin/activate

echo "Updating pip and installing dependencies..."
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

# ---- Auto-formatting Setup (Invisibly) ----
echo "Checking developer tools..."
pip install --quiet pre-commit
pre-commit install > /dev/null

# ---- Port check & fallback ----
PORT=8000

check_port() {
    if command -v ss &>/dev/null; then
        ss -tlnp "sport = $1" 2>/dev/null | grep -q LISTEN
    elif command -v lsof &>/dev/null; then
        lsof -ti :"$1" &>/dev/null
    else
        return 1
    fi
}

find_free_port() {
    local p="$1"
    while check_port "$p"; do
        p=$((p + 1))
    done
    echo "$p"
}

if check_port "$PORT"; then
    echo -e "\033[1;33m⚠  Port $PORT is already in use.\033[0m"
    echo "  1) Kill the existing process and restart"
    echo "  2) Use a different port (auto)"
    echo "  3) Abort"
    read -rp "  Choose [1-3]: " choice
    case "$choice" in
        1)
            if command -v ss &>/dev/null; then
                PID=$(ss -tlnp "sport = $PORT" 2>/dev/null | grep LISTEN | awk '{print $NF}' | grep -oP '(?<=pid=)\d+')
            elif command -v lsof &>/dev/null; then
                PID=$(lsof -ti :"$PORT")
            fi
            if [ -n "$PID" ]; then
                echo "  Killing PID $PID..."
                kill "$PID" 2>/dev/null || kill -9 "$PID" 2>/dev/null || true
                sleep 1
            else
                echo "  Could not determine PID. Trying fallback port instead."
                PORT=$(find_free_port "$((PORT + 1))")
                echo -e "  Using port \033[1;32m$PORT\033[0m instead."
            fi
            ;;
        2)
            PORT=$(find_free_port "$((PORT + 1))")
            echo -e "  Using port \033[1;32m$PORT\033[0m instead."
            ;;
        *)
            echo "Aborted."
            exit 1
            ;;
    esac
fi

# ---- Launch ----
clear
echo -e "\033[1;34m============================================\033[0m"
echo -e "\033[1;34m         Starting Server...\033[0m"
echo -e "\033[1;34m============================================\033[0m"
echo ""
echo -e "  Local site:    \033[1;32mhttp://127.0.0.1:$PORT\033[0m"
echo -e "  API docs:      \033[1;32mhttp://127.0.0.1:$PORT/docs\033[0m"
echo ""
echo -e "\033[1;34m============================================\033[0m"
echo ""

cleanup() {
    echo ""
    echo "Shutting down..."
    exit 0
}
trap cleanup SIGINT SIGTERM

uvicorn app.main:app --reload --port "$PORT"
