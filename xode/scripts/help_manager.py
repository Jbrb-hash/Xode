"""Help menus for the Xode terminal."""

from textwrap import dedent


def help() -> None:
    print(dedent("""\
        ==================== Help ====================

        General:
            help                                  Show this menu
            exit                                  Exit Xode
            import script[path/to/file.py]        Import a Python script
            script.run path[path/to/script.txt]   Run a text script
            scriptrunner.run path[path/to/script.txt]
            filesystem.help                       Show all filesystem commands

        Scripts and functions:
            library.command name[value]
            Pass at least one argument to a function. Arguments are passed together
            to the function as a dictionary.
            Quote an entire argument if its value contains spaces.

        Available built-in functions:
            time.time name[value]                  Current time (HH:MM:SS)
            time.date name[value]                  Current date (DD-MM-YYYY)
            time.both name[value]                  Current date and time
            system_info.get_os_name name[value]    Operating system name
            system_info.get_os_release name[value] Operating system release
            system_info.get_os_version name[value] Operating system version
            system_info.get_architecture name[value] System architecture
            system_info.get_hostname name[value]   Hostname
            system_info.get_processor name[value]  Processor
            system_info.get_cpu_cores name[value]  Number of CPU cores

        Filesystem commands (all paths stay inside the configured root):
            filesystem.root path[path]                Set the root folder
            filesystem.root                           Show the configured root folder
            filesystem.pwd                            Show the root and current folder
            filesystem.cd path[path]                  Go to a folder; .. goes up
            filesystem.cd                             Go to the root folder
            filesystem.chdir path[path]               Alias for cd
            filesystem.open path[path]                Alias for cd
            filesystem.home                           Go to the root folder
            filesystem.mkdir path[path]               Create a directory
            filesystem.makedir path[path]              Alias for mkdir
            filesystem.folder path[path]               Alias for mkdir
            filesystem.touch path[path]                Create an empty file
            filesystem.create path[path]               Alias for touch
            filesystem.write path[path] content[text]  Write or overwrite a file
            filesystem.write_file path[path] content[text] Alias for write
            filesystem.read path[path]                 Print a text file
            filesystem.read_file path[path]            Alias for read
            filesystem.cat path[path]                  Alias for read
            filesystem.ls [path[path]]                 List current folder or given path
            filesystem.list [path[path]]               Alias for ls
            filesystem.info [path[path]]               Show type, size/count, and date
            filesystem.copy source[path] destination[path]
            filesystem.cp source[path] destination[path] Alias for copy
            filesystem.move source[path] destination[path]
            filesystem.mv source[path] destination[path] Alias for move
            filesystem.rename path[path] name[new_name]
            filesystem.exists path[path]              Check whether a path exists
            filesystem.check path[path]               Alias for exists
            filesystem.delete path[path]              Move an item to the trash
            filesystem.remove path[path]              Alias for delete
            filesystem.rm path[path]                  Alias for delete
            filesystem.trash                          List items in the trash
            filesystem.restore path[id_or_name]       Restore an item from the trash
            filesystem.empty_trash                   Empty the trash

        Delete and empty_trash ask for confirmation. Use confirm[yes] to confirm
        without a prompt, or confirm[no] to cancel.
        Quote the entire argument if its value contains spaces. Relative paths
        start in the current folder; paths starting with / are relative to the root.
        ================================================="""))
