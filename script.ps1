param(
    [switch]$UseDocker  # Optional flag to also run docker-compose
)

# Define the tasks (each will open in a new Windows Terminal tab)
$tasks = @(
    @{ 
        Title = "Flask App";
        Command = "cd UrbanFix-flask; python -m venv venv; python app.py"
    },
    @{ 
        Title = "Expo App";
        Command = "cd UrbanFix-ReactNative; npx expo start"
    }
)

# If -UseDocker is passed, add docker-compose task
if ($UseDocker) {
    $tasks += @{
        Title = "Docker";
        Command = "cd docker; docker-compose up"
    }
}

# Build the Windows Terminal command
$wtCommand = "wt"

foreach ($task in $tasks) {
    $title = $task.Title
    $command = $task.Command

    # Open a new tab with the specified title and interactive command
    $wtCommand += " new-tab --title `"$title`" powershell -NoExit -Command `"$command`" ;"
}

# Launch Windows Terminal with all tabs
Write-Host "Launching tasks in separate Windows Terminal tabs..."
Invoke-Expression $wtCommand

Write-Host "`nAll tasks started in interactive tabs. Close tabs manually when finished."
Write-Host "To stop Docker containers, run 'docker-compose down' in the Docker tab."