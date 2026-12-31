import re
import shlex

import scripts.filesystem as filesystem
import scripts.help_manager as help_manager
import scripts.import_manager as import_manager
import scripts.route_to_lib as route_to_lib
import scripts.script_runner as script_runner


ARGUMENT_PATTERN = re.compile(
    r"(?P<name>[A-Za-z_][A-Za-z0-9_]*)\[(?P<value>[^]]+)\]"
)
IMPORT_PATTERN = re.compile(
    r"import\s+script\[(?P<path>[^]]+)\]",
    re.IGNORECASE,
)


def parse_command(command: str) -> dict:
    parts = shlex.split(command)
    if not parts:
        raise ValueError("No command was entered.")

    library_name, separator, action_name = parts[0].partition(".")
    if not separator or not library_name or not action_name:
        raise ValueError("Use this format: library.action")

    arguments = {}
    for part in parts[1:]:
        match = ARGUMENT_PATTERN.fullmatch(part)
        if not match:
            raise ValueError(
                f"Invalid argument: {part}. Use this format: name[value]."
            )

        argument_name = match["name"]
        if argument_name in arguments:
            raise ValueError(f"Argument '{argument_name}' was provided more than once.")

        arguments[argument_name] = match["value"]

    return {
        "lib": library_name,
        "com": action_name,
        "args": arguments,
    }


def handle_import_command(command: str) -> None:
    match = IMPORT_PATTERN.fullmatch(command)
    if not match:
        raise ValueError("Use this format: import script[/path/to/script.py]")

    destination = import_manager.import_script(match["path"])
    print(f"Script imported to: {destination}")


def execute_command(command: str) -> bool:
    normalized_command = command.casefold()

    if normalized_command == "exit":
        print("Program stopped.")
        return False

    if normalized_command == "help":
        help_manager.help()
    elif normalized_command.startswith("import "):
        handle_import_command(command)
    elif normalized_command.startswith(("script.run", "scriptrunner.run")):
        return script_runner.run(command, executor=execute_command)
    elif normalized_command.startswith("filesystem."):
        filesystem.run(command)
    else:
        command_data = parse_command(command)
        result = route_to_lib.verwerk(command_data)
        print("Data:", command_data)
        print("Result:", result)

    return True


def main() -> None:
    print("Terminal started.")
    print("Type 'exit' to quit.")
    print("Type 'help' to see the help menu.\n")

    while True:
        try:
            command = input(">> ").strip()
            if command and not execute_command(command):
                break
        except (ValueError, TypeError) as error:
            print(f"Error: {error}")
        except (EOFError, KeyboardInterrupt):
            print("\nProgram stopped.")
            break
        except Exception as error:
            print(f"Error: {type(error).__name__}: {error}")


if __name__ == "__main__":
    main()
