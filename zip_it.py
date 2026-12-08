"""Compress each folder next to this script into its own <folder>.zip.

Run it from the directory that holds the folders. It lists what it will compress,
asks for confirmation, and replaces existing zips only when the new one completes.
Folders named in zip_it_exceptions.txt (one per line) are skipped.
Needs Python 3.12 or later and only the standard library.
"""

import sys

if sys.version_info < (3, 12):  # path.isjunction needs 3.12
    print(f"zip-it needs Python 3.12 or later (this is {sys.version.split()[0]}).")
    input("\nPress Enter to close this window ")
    raise SystemExit(1)

from io import TextIOWrapper
from os import listdir, path, remove, replace
from shutil import make_archive
from time import perf_counter
from unicodedata import normalize

EXCEPTIONS_FILENAME = "zip_it_exceptions.txt"


def name_key(name: str) -> str:
    """Comparison form of a folder name: Unicode-normalized and case-insensitive."""
    return normalize("NFC", name).casefold()


def read_exceptions(file: str) -> set[str]:
    """Folder names to exclude: one per line, ignoring blank lines and '#' comments."""
    exceptions = set()
    with open(file, "r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                exceptions.add(name_key(line.rstrip("/\\")))
    return exceptions


def is_target(script_dir: str, entry: str, exceptions: set[str]) -> bool:
    """Real folders only (symlinks and junctions are skipped), not in 'exceptions'."""
    full = path.join(script_dir, entry)
    return (
        path.isdir(full)
        and not path.islink(full)
        and not path.isjunction(full)
        and name_key(entry) not in exceptions
    )


def list_entries(script_dir: str) -> list[str]:
    """Names in 'script_dir', sorted alphabetically ignoring case."""
    # listdir order is arbitrary, so sort for the same output on every OS
    return sorted(listdir(script_dir), key=lambda e: (name_key(e), e))


def find_folders(script_dir: str, exceptions: set[str]) -> list[str]:
    """Folders in 'script_dir' to compress, excluding the ones in 'exceptions'."""
    return [e for e in list_entries(script_dir) if is_target(script_dir, e, exceptions)]


def find_excluded(script_dir: str, exceptions: set[str]) -> list[str]:
    """Real folders in 'script_dir' skipped because they are in 'exceptions'."""
    return [
        e
        for e in list_entries(script_dir)
        if name_key(e) in exceptions and is_target(script_dir, e, set())
    ]


def compress_folders(script_dir: str, folders: list[str]) -> list[str]:
    """Compresses each of 'folders' in 'script_dir'. Returns the ones that failed."""
    failed = []
    for folder in folders:
        print(f"-> {folder}.zip")
        tmp = path.join(script_dir, f".{folder}.zit")  # ".zip" is appended
        start = perf_counter()
        try:
            make_archive(tmp, "zip", script_dir, folder)
            replace(f"{tmp}.zip", path.join(script_dir, f"{folder}.zip"))
            print(f"\tComplete! ({perf_counter() - start:.1f} s)")
        except Exception as e:
            print(f"\tError: {e}")
            failed.append(folder)
        finally:
            if path.exists(f"{tmp}.zip"):
                remove(f"{tmp}.zip")
    return failed


def confirm(question: str) -> bool:
    """Asks a yes/no question. An empty answer means yes."""
    while True:
        answer = input(f"{question} [Y/n] ").strip().lower()
        if answer in ("", "y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please answer 'y' or 'n'.")


def run() -> None:
    # the folders to compress are the ones next to this script
    script_dir = path.dirname(path.abspath(__file__))
    print("Looking for folders in:", script_dir)

    # read exceptions file
    exceptions = set()
    exceptions_file = path.join(script_dir, EXCEPTIONS_FILENAME)
    if path.exists(exceptions_file):
        exceptions = read_exceptions(exceptions_file)
        print(f"{EXCEPTIONS_FILENAME} file found.")

    # list folders to compress
    folders = find_folders(script_dir, exceptions)
    if folders:
        print("\nThe following folders will be compressed:")
        for folder in folders:
            print(f"-> {folder}")
    else:
        print("\nNo folders to compress.")

    # show what the exceptions file excluded
    excluded = find_excluded(script_dir, exceptions)
    if excluded:
        print(f"\nExcluded by {EXCEPTIONS_FILENAME}:")
        for folder in excluded:
            print(f"-> {folder}")
    unmatched = exceptions - {name_key(e) for e in excluded}
    if unmatched:
        print("\nWarning: no folder matches these exceptions:")
        for name in sorted(unmatched):
            print(f"-> {name}")

    if folders and confirm("\nDo you want to proceed?"):
        print("\nCompressing:")
        failed = compress_folders(script_dir, folders)
        print(f"\nDone: {len(folders) - len(failed)} compressed, {len(failed)} failed.")
        for folder in failed:
            print(f"-> {folder}")


def main() -> None:
    if isinstance(sys.stdout, TextIOWrapper):
        # folder names the output encoding can't represent are escaped, not fatal
        sys.stdout.reconfigure(errors="backslashreplace")
    try:
        run()
    except (KeyboardInterrupt, EOFError):  # Ctrl+C, or Ctrl+D / Ctrl+Z at a prompt
        print("\nCancelled.")
        return
    except Exception as e:
        print(f"\nUnexpected error: {type(e).__name__}: {e}")
    try:
        input("\nPress Enter to finish the program or close this window ")
    except (KeyboardInterrupt, EOFError):
        pass


if __name__ == "__main__":
    main()
