#! /usr/bin/env python3

"""This app will use i3ipc to get the current desktop and kill all apps on it"""

import i3ipc

def open_ipc_connection():
    i3 = i3ipc.Connection()
    return i3

def get_current_desktop(i3) -> str:
    """Get the current desktop"""
    current_desktop = i3.get_tree().find_focused().workspace().name
    return current_desktop

def kill_apps_on_desktop(i3, desktop: str):
    """Kill all apps on the given desktop"""
    # Send kill command to workspace=desktop
    i3.command('[workspace="%s"] kill' % desktop)

i3 = open_ipc_connection()

current_desktop = get_current_desktop(i3)

kill_apps_on_desktop(i3, current_desktop)

