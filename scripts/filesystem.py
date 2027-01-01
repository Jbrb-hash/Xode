"""
Real filesystem module — everything stays inside one root folder.

The root is the folder you point it to, e.g. a USB stick or a fixed map:
    filesystem.root[path[E:/MijnStick]]
    filesystem.root[path[/home/ubuntu/mijn_map]]

After that you "live" inside that root:
    filesystem.pwd                      -> where am I?
    filesystem.cd[path[documenten]]     -> go into a subfolder
    filesystem.ls                       -> what's in the folder I'm in?
    filesystem.read[path[tekst.txt]]    -> relative to the current folder
    filesystem.read[path[/documenten/tekst.txt]]  -> from the root (leading /)

Nothing can escape the root: "../.." above the root or an absolute path
outside the root is blocked.

Run this file directly for the interactive mode:
    python filesystem.py
"""

from __future__ import annotations

import json
import os
import re
import shutil
from datetime import datetime
from pathlib import Path

COMMAND_PATTERN = re.compile(
    r"^filesystem(?:\.|\s+)([a-zA-Z_][a-zA-Z0-9_]*)",
    re.IGNORECASE,
)
ARGUMENT_PATTERN = re.compile(r"([a-zA-Z_][a-zA-Z0-9_]*)\[(.*?)\]", re.DOTALL)
POSITIONAL_PATTERN = re.compile(r"^\[(.*)\]\s*$", re.DOTALL)
WINDOWS_ABS_PATTERN = re.compile(r"^[a-zA-Z]:[\\/]")

TRASH_NAME = ".trash"

# ---------------------------------------------------------------------------
# State: the root folder and the folder we are currently in (relative to root)
# ---------------------------------------------------------------------------
ROOT: Path | None = None
CURRENT_REL: Path = Path(".")


def set_root(path: str | Path) -> Path:
    """Set the root folder (created if needed) and go to it."""
    global ROOT, CURRENT_REL
    raw = str(path).strip().strip("\"'")
    if not raw:
        raise ValueError("Empty root path. Usage: filesystem.root[path[your_folder]]")
    candidate = Path(raw).expanduser()
    if not candidate.is_absolute():
        candidate = Path.cwd() / candidate
    candidate.mkdir(parents=True, exist_ok=True)
    if not candidate.is_dir():
        raise NotADirectoryError(f"Root is not a folder: {candidate}")
    ROOT = candidate.resolve()
    CURRENT_REL = Path(".")
    # Always have a trash folder ready inside the root.
    (ROOT / TRASH_NAME).mkdir(exist_ok=True)
    return ROOT


def get_root() -> Path:
    if ROOT is None:
        raise RuntimeError(
            "No root folder set yet. First run: filesystem.root[path[your_folder]]"
        )
    return ROOT


def get_current() -> Path:
    """Absolute path of the folder we are currently in."""
    return get_root() / CURRENT_REL


def display_path(absolute: Path) -> str:
    """Show a path the virtual way: '/' is the root, e.g. /documenten/tekst.txt"""
    root = get_root()
    try:
        rel = absolute.resolve().relative_to(root)
    except ValueError:
        return str(absolute)
    if str(rel) == ".":
        return "/"
    return "/" + rel.as_posix()


def resolve_path(raw: str | None) -> Path:
    """
    Turn a user path into a real absolute path inside the root.

    - "" or "."        -> current folder
    - "/sub/thing"     -> from the root
    - "sub/thing"      -> relative to the current folder
    - ".."             -> one folder up (never above the root)
    - absolute path    -> only allowed if it is inside the root
    """
    root = get_root()
    current = get_current()
    text = (raw or "").strip().strip("\"'")

    if text in ("", "."):
        candidate = current
    elif text in ("/", "\\", "home", "root", "~"):
        candidate = root
    elif text.startswith(("/", "\\")):
        candidate = root / text.lstrip("/\\")
    elif Path(text).is_absolute() or WINDOWS_ABS_PATTERN.match(text):
        candidate = Path(text)
    else:
        candidate = current / text

    resolved = candidate.resolve()
    if resolved != root and root not in resolved.parents:
        raise PermissionError(
            f"Blocked: '{raw}' is outside the root folder {root}. "
            "Everything must stay inside the root."
        )
    return resolved


def resolve_destination(source: Path, raw: str) -> Path:
    """Destination for copy/move: an existing folder means 'into that folder'."""
    destination = resolve_path(raw)
    if destination.is_dir():
        destination = destination / source.name
    return destination


# ---------------------------------------------------------------------------
# Parsing (same style as before: filesystem.command name[value] ...)
# ---------------------------------------------------------------------------
def parse_command(command: str) -> tuple[str, dict[str, str]]:
    command = command.strip()
    match = COMMAND_PATTERN.match(command)

    if not match:
        raise ValueError("Usage: filesystem.command argument[value]")

    action = match.group(1).lower()
    argument_text = command[match.end():]
    arguments: dict[str, str] = {}

    for name, value in ARGUMENT_PATTERN.findall(argument_text):
        if name in arguments:
            raise ValueError(f"Argument '{name}' was provided more than once.")
        arguments[name] = value

    # Shorthand without a name, e.g. filesystem.cd[documenten] or filesystem.cd[..]
    if not arguments:
        positional = POSITIONAL_PATTERN.match(argument_text.strip())
        if positional:
            arguments["path"] = positional.group(1)

    return action, arguments


def require_argument(arguments: dict[str, str], name: str, *aliases: str) -> str:
    for candidate in (name, *aliases):
        if candidate in arguments:
            return arguments[candidate]
    raise ValueError(f"Missing required argument: {name}[value]")


def confirm_action(arguments: dict[str, str], question: str) -> bool:
    """Yes-argument, or ask on the terminal (interactive mode)."""
    given = arguments.get("confirm", "").strip().lower()
    if given in ("yes", "true", "1"):
        return True
    if given in ("no", "false", "0"):
        return False
    try:
        answer = input(f"{question} Type 'yes' to confirm: ").strip().lower()
    except EOFError:
        return False
    return answer == "yes"


# ---------------------------------------------------------------------------
# Trash (prullenbak) inside the root: ROOT/.trash + manifest.json
# ---------------------------------------------------------------------------
def trash_folder() -> Path:
    folder = get_root() / TRASH_NAME
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def trash_manifest_path() -> Path:
    return trash_folder() / "manifest.json"


def load_manifest() -> dict[str, str]:
    path = trash_manifest_path()
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def save_manifest(manifest: dict[str, str]) -> None:
    trash_manifest_path().write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def send_to_trash(path: Path) -> str:
    """Move a file/folder into the trash and remember where it came from."""
    trash = trash_folder()
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    trash_id = f"{stamp}_{path.name}"
    destination = trash / trash_id
    counter = 1
    while destination.exists():
        counter += 1
        trash_id = f"{stamp}_{counter}_{path.name}"
        destination = trash / trash_id

    original_virtual = display_path(path)
    shutil.move(str(path), str(destination))

    manifest = load_manifest()
    manifest[trash_id] = original_virtual
    save_manifest(manifest)
    return trash_id


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------
def ensure_exists(path: Path) -> None:
    if not path.exists():
        raise FileNotFoundError(f"Path does not exist: {display_path(path)}")


def create_parent_directory(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# The commands
# ---------------------------------------------------------------------------
def run(command: str) -> None:
    global CURRENT_REL
    action, arguments = parse_command(command)

    # --- root / navigation -------------------------------------------------
    if action == "root":
        if "path" in arguments:
            root = set_root(arguments["path"])
            print(f"Root set to: {root}")
            print("Current folder: /")
        else:
            print(f"Root: {get_root()}")
        return

    if action == "pwd":
        print(f"Root: {get_root()}")
        print(f"Current folder: {display_path(get_current())}  ({get_current()})")
        return

    if action in ("cd", "chdir", "open"):
        # cd without a path (or cd[/], cd[home]) goes back to the root.
        raw = arguments.get("path", "/")
        target = resolve_path(raw)
        ensure_exists(target)
        if not target.is_dir():
            raise NotADirectoryError(f"Not a folder: {display_path(target)}")
        CURRENT_REL = target.relative_to(get_root())
        print(f"Current folder: {display_path(get_current())}")
        return

    if action == "home":
        CURRENT_REL = Path(".")
        print(f"Current folder: /")
        return

    if action == "help":
        print(
            "Commands (everything stays inside the root folder):\n"
            "  filesystem.root[path[...]]     set the root folder\n"
            "  filesystem.pwd                 show root + current folder\n"
            "  filesystem.cd[path[...]]       go into a folder (.. = up, / = root)\n"
            "  filesystem.ls                  list current folder\n"
            "  filesystem.ls[path[...]]       list that folder\n"
            "  filesystem.mkdir[path[...]]    create a folder\n"
            "  filesystem.touch[path[...]]    create an empty file\n"
            "  filesystem.write[path[...] content[...]]  write a file\n"
            "  filesystem.read[path[...]]     read a file\n"
            "  filesystem.info[path[...]]     size / dates / type of a file or folder\n"
            "  filesystem.copy[source[...] destination[...]]\n"
            "  filesystem.move[source[...] destination[...]]\n"
            "  filesystem.rename[path[...] name[...]]  rename in the same folder\n"
            "  filesystem.exists[path[...]]\n"
            "  filesystem.delete[path[...]]   (asks for confirmation, goes to trash)\n"
            "  filesystem.trash               list the trash\n"
            "  filesystem.restore[path[...]]  restore from the trash\n"
            "  filesystem.empty_trash         empty the trash (asks for confirmation)\n"
            "  filesystem.home                go back to the root"
        )
        return

    # --- trash commands ------------------------------------------------------
    if action == "trash":
        manifest = load_manifest()
        trash = trash_folder()
        if not manifest:
            print("Trash is empty.")
            return
        for trash_id in sorted(manifest):
            item = trash / trash_id
            kind = "DIRECTORY" if item.is_dir() else "FILE"
            print(f"[{kind}] {trash_id}   (was: {manifest[trash_id]})")
        return

    if action == "restore":
        raw = require_argument(arguments, "path", "id", "name")
        trash = trash_folder()
        manifest = load_manifest()
        # Accept the trash id, or just the original file/folder name.
        trash_id = raw.strip()
        if trash_id not in manifest:
            matches = [tid for tid in manifest if tid.endswith("_" + trash_id)]
            if len(matches) == 1:
                trash_id = matches[0]
            else:
                raise FileNotFoundError(f"Not found in trash: {raw}")
        item = trash / trash_id
        ensure_exists(item)
        original_virtual = manifest[trash_id]
        destination = resolve_path(original_virtual)
        if destination.exists():
            raise FileExistsError(
                f"Something already exists at {original_virtual}. "
                "Move or delete that first."
            )
        create_parent_directory(destination)
        shutil.move(str(item), str(destination))
        del manifest[trash_id]
        save_manifest(manifest)
        print(f"Restored: {original_virtual}")
        return

    if action == "empty_trash":
        trash = trash_folder()
        if not any(p.name != "manifest.json" for p in trash.iterdir()):
            print("Trash is already empty.")
            return
        if not confirm_action(arguments, "Empty the trash for good?"):
            print("Cancelled. Trash kept.")
            return
        for item in list(trash.iterdir()):
            if item.is_dir():
                shutil.rmtree(item)
            else:
                item.unlink()
        save_manifest({})
        print("Trash emptied.")
        return

    # --- creating / writing --------------------------------------------------
    if action in ("mkdir", "makedir", "folder"):
        path = resolve_path(require_argument(arguments, "path"))
        path.mkdir(parents=True, exist_ok=True)
        print(f"Directory created: {display_path(path)}")

    elif action in ("touch", "create"):
        path = resolve_path(require_argument(arguments, "path"))
        create_parent_directory(path)
        path.touch(exist_ok=True)
        print(f"File created: {display_path(path)}")

    elif action in ("write", "write_file"):
        path = resolve_path(require_argument(arguments, "path"))
        content = require_argument(arguments, "content")
        create_parent_directory(path)
        path.write_text(content, encoding="utf-8")
        print(f"File written: {display_path(path)}")

    # --- reading / listing / info -------------------------------------------
    elif action in ("read", "read_file", "cat"):
        path = resolve_path(require_argument(arguments, "path"))
        ensure_exists(path)
        if not path.is_file():
            raise IsADirectoryError(f"Not a file: {display_path(path)}")
        print(path.read_text(encoding="utf-8"))

    elif action in ("ls", "list"):
        path = resolve_path(arguments.get("path"))  # no path = current folder
        ensure_exists(path)
        if path.is_file():
            print(display_path(path))
            return
        for item in sorted(path.iterdir()):
            if item.name == TRASH_NAME and path == get_root():
                continue  # keep the trash out of the normal listing
            item_type = "DIRECTORY" if item.is_dir() else "FILE"
            print(f"[{item_type}] {item.name}")

    elif action == "info":
        path = resolve_path(arguments.get("path"))  # no path = current folder
        ensure_exists(path)
        stat = path.stat()
        modified = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
        if path.is_dir():
            count = sum(1 for _ in path.iterdir())
            print(f"Path:     {display_path(path)}")
            print(f"Type:     DIRECTORY")
            print(f"Items:    {count}")
            print(f"Modified: {modified}")
            print(f"Real path: {path}")
        else:
            print(f"Path:     {display_path(path)}")
            print(f"Type:     FILE")
            print(f"Size:     {stat.st_size} bytes")
            print(f"Modified: {modified}")
            print(f"Real path: {path}")

    # --- copy / move / rename -------------------------------------------------
    elif action in ("copy", "cp"):
        source = resolve_path(require_argument(arguments, "source", "path"))
        destination = resolve_destination(
            source, require_argument(arguments, "destination", "dest", "target")
        )
        ensure_exists(source)
        create_parent_directory(destination)
        if source.is_dir():
            shutil.copytree(source, destination, dirs_exist_ok=True)
        else:
            shutil.copy2(source, destination)
        print(f"Copied: {display_path(source)} -> {display_path(destination)}")

    elif action in ("move", "mv"):
        source = resolve_path(require_argument(arguments, "source", "path"))
        destination = resolve_destination(
            source, require_argument(arguments, "destination", "dest", "target")
        )
        ensure_exists(source)
        if source == get_root():
            raise PermissionError("You cannot move the root folder itself.")
        create_parent_directory(destination)
        shutil.move(str(source), str(destination))
        print(f"Moved: {display_path(source)} -> {display_path(destination)}")

    elif action == "rename":
        source = resolve_path(require_argument(arguments, "path", "source"))
        new_name = require_argument(arguments, "name", "new_name", "destination")
        ensure_exists(source)
        if source == get_root():
            raise PermissionError("You cannot rename the root folder itself.")
        # Rename = new name in the SAME folder. Use move for another folder.
        if "/" in new_name or "\\" in new_name:
            raise ValueError(
                "Rename only changes the name, not the folder. "
                "Use filesystem.move to put it in another folder."
            )
        destination = source.parent / new_name
        if destination.exists():
            raise FileExistsError(f"That name already exists: {display_path(destination)}")
        source.rename(destination)
        print(f"Renamed: {display_path(source)} -> {display_path(destination)}")

    # --- delete (confirmation + trash) ----------------------------------------
    elif action in ("delete", "remove", "rm"):
        path = resolve_path(require_argument(arguments, "path"))
        ensure_exists(path)
        if path == get_root():
            raise PermissionError("You cannot delete the root folder itself.")
        if not confirm_action(
            arguments, f"Move {display_path(path)} to the trash?"
        ):
            print("Cancelled. Nothing deleted.")
            return
        # If we are standing in the folder (or inside it), step back out first.
        current = get_current()
        if current == path or path in current.parents:
            remaining = current
            while remaining != path and remaining != get_root():
                remaining = remaining.parent
            CURRENT_REL = remaining.parent.relative_to(get_root()) \
                if remaining == path else CURRENT_REL
            if not (get_root() / CURRENT_REL).exists():
                CURRENT_REL = Path(".")
        trash_id = send_to_trash(path)
        print(f"Moved to trash: {display_path(path)} (trash id: {trash_id})")

    elif action in ("exists", "check"):
        path = resolve_path(require_argument(arguments, "path"))
        status = "Exists" if path.exists() else "Does not exist"
        print(f"{status}: {display_path(path)}")

    else:
        raise ValueError(f"Unknown filesystem command: {action}")


def interactive() -> None:
    print("Welcome to your filesystem.")
    print("Everything stays inside the root folder you choose.")
    print("Type filesystem.help for all commands, or 'exit' to stop.\n")

    if ROOT is None:
        answer = input(
            "Root folder (the main folder, e.g. on a USB stick) "
            "[empty = current folder]: "
        ).strip()
        set_root(answer if answer else Path.cwd())
        print(f"Root folder: {ROOT}\n")

    while True:
        prompt_path = display_path(get_current())
        root_name = get_root().name or str(get_root())
        try:
            command = input(f"[{root_name}]{prompt_path} > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nStopped.")
            return

        if not command:
            continue
        if command.lower() in ("exit", "quit", "stop", "q"):
            print("Stopped. Bye!")
            return

        try:
            run(command)
        except Exception as error:  # keep the loop alive on mistakes
            print(f"Error: {error}")


if __name__ == "__main__":
    interactive()
