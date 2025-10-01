#! /usr/bin/env python3
# Script to set up i3 workspaces
# using rofi to select the workspace
# and i3's IPC interface to set it up
import yaml
import subprocess
import i3ipc
import json
from time import sleep

# Define a workspace class for configuration options
class Workspace:
    def __init__(self, name, description, working_directory, identifier, layout_name, primary_app, apps):
        self.name = name
        self.description = description
        self.working_directory = working_directory
        self.identifier = identifier
        self.layout_name = layout_name
        self.primary_app = primary_app
        self.apps = apps

# Define an apps class for configuration options
class App:
    def __init__(self, run_in_kitty, command, working_directory, title):
        self.run_in_kitty = run_in_kitty
        self.command = command
        self.working_directory = working_directory
        self.title = title

def create_workspace_objects() -> list[object]:
    # Read the configuration file
    with open("/home/joachim/.config/i3/bin/set_up_workspaces.yaml") as file:
        data = yaml.safe_load(file)
        workspaces = [
            Workspace(
                name = workspace_name,
                description = workspace_data["description"],
                working_directory = workspace_data["working_directory"],
                identifier = workspace_data["identifier"],
                layout_name = workspace_data["layout_name"],
                primary_app = workspace_data["primary_app"],
                apps=[
                    App(
                        run_in_kitty = app["run_in_kitty"],
                        command = app["command"],
                        working_directory = app["working_directory"],
                        title = app["title"],
                    )
                    for app in workspace_data["apps"]
                ],
            )
            for workspace_name, workspace_data in data["workspaces"].items()
        ]
    return workspaces

def select_workspace(workspaces: list[object]) -> object:
    # Create a string with all workspaces
    workspace_string = "\n".join([w.name for w in workspaces])
    # Call rofi to select a workspace
    selected_workspace = subprocess.run(
        ["rofi", "-theme", "/home/joachim/.config/rofi/joworkspace.rasi", "-dmenu", "-p", "Select workspace"],
        input=workspace_string,
        stdout=subprocess.PIPE,
        text=True,
    ).stdout.strip()
    # Find the selected workspace
    for workspace in workspaces:
        if workspace.name == selected_workspace:
            return workspace
    return None

def check_workspace(workspace_identifier):
    # Create a string with all workspaces
    workspace_string = "\n".join([w.name for w in workspaces])
    # Call rofi to select a workspace
    selected_workspace = subprocess.run(
        ["rofi", "-theme", "/home/joachim/.config/rofi/joworkspace.rasi", "-dmenu", "-p", "Select workspace"],
        input=workspace_string,
        stdout=subprocess.PIPE,
        text=True,
    ).stdout.strip()
    # Find the selected workspace
    for workspace in workspaces:
        if workspace.name == selected_workspace:
            return workspace
    return None

def check_workspace(workspace_identifier):
    i3 = i3ipc.Connection()
    # Get the i3 tree
    i3_tree_json = i3.command("get_tree")
    # Parse object tree
    i3_tree = json.loads(i3_tree_json)
    # Find out if the workspace is already occupied
    if i3_tree["nodes"][0]["nodes"][1]["name"] == workspace_identifier:
        return True
    return False
    
def kill_apps_workspace(workspace):
    i3.command(f"[workspace={workspace.identifier}] kill")
    
def set_up_workspace(workspace):
    print(f'Selected workspace: {workspace.identifier}')
    # Connect to i3's IPC interface
    i3 = i3ipc.Connection()
    # Send the command to set up the workspace
    i3.command(
        f"workspace {workspace.identifier}; append_layout ~/.config/i3/layouts/{workspace.layout_name}.json"
    )
    # Send the commands to start the applications using subprocess
    for app in workspace.apps:
        if app.working_directory == "none":
            app.working_directory = workspace.working_directory
        if app.run_in_kitty:
            i3.command(
                f"exec --no-startup-id /usr/bin/kitty --title {app.title} --directory {app.working_directory} --detach {app.command}"
            )
        else:
            i3.command(
                f"exec --no-startup-id {app.command} --title {app.title} --working-directory {app.working_directory}"
            )

    sleep(1)
    # Focus the primary app
    i3.command(f"[title={workspace.primary_app}] focus"
    )
            
# Create the workspace objects
workspaces = create_workspace_objects()
# Select a workspace
workspace = select_workspace(workspaces)
if workspace is None:
    print("No workspace selected\nGoodbye!")
    exit(1)

# if check_workspace(str(workspace.identifier)):
#     kill_apps_workspace(workspace)
print(f'Selected workspace: {workspace.name}')

# Set up the selected workspace
set_up_workspace(workspace)

exit(0)
    

