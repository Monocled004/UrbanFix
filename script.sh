#!/bin/bash

# Check if the UseDocker flag is passed as an argument
USE_DOCKER=false
if [[ "$1" == "--use-docker" ]]; then
  USE_DOCKER=true
fi

# Get the script directory
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# Define tasks (Flask and Expo)
TASKS=(
  "Flask App|cd '$SCRIPT_DIR/UrbanFix-flask' && python -m venv venv && python app.py"
  "Expo App|cd '$SCRIPT_DIR/UrbanFix-ReactNative' && npx expo start"
)

# Add Docker task if requested
if $USE_DOCKER; then
  TASKS+=(
    "Docker|cd '$SCRIPT_DIR/docker' && docker compose up"
  )
fi

# Start each task in a new terminal tab
for task in "${TASKS[@]}"; do
  # Split task into title and command
  TITLE=$(echo "$task" | cut -d '|' -f 1)
  COMMAND=$(echo "$task" | cut -d '|' -f 2)

  echo "Starting new terminal tab for: $TITLE"

  # Check if Kitty is installed; if not, fall back to default terminal
  if command -v kitty &>/dev/null; then
    kitty @ launch --title="$TITLE" bash -c "$COMMAND; exec bash"
  else
    # For the default terminal (e.g., GNOME, XFCE, etc.)
    # We'll assume 'gnome-terminal' as the default, but you can replace it if needed
    if command -v gnome-terminal &>/dev/null; then
      gnome-terminal --tab --title="$TITLE" -- bash -c "$COMMAND; exec bash"
    else
      # Fallback to kitty if no default terminal is found
      kitty @ launch --title="$TITLE" bash -c "$COMMAND; exec bash"
    fi
  fi
done

# Final message
echo ""
echo "All tasks started in separate terminal tabs (working directory: $SCRIPT_DIR)."
echo "Close each tab manually when done."
echo "To stop Docker containers, run 'docker-compose down' in the Docker tab."
