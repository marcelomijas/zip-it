import sys

if sys.version_info < (3, 12):  # path.isjunction needs 3.12; checked before anything else can fail
    print(f"zip-it needs Python 3.12 or later (this is {sys.version.split()[0]}).")
    input("\nPress Enter to close this window ")
    raise SystemExit(1)

from os import listdir, path, remove, replace
from shutil import make_archive
from time import perf_counter
from unicodedata import normalize


def name_key(name: str) -> str:
    """Comparison form of a folder name: Unicode-normalized and case-insensitive."""
    return normalize("NFC", name).casefold()


def read_exceptions(file: str) -> set[str]:
    """Folder names to exclude: one per line, ignoring blank lines and '#' comments."""
    ze = set()
    with open(file, "r", encoding="utf-8-sig") as fe:
        for line in fe:
            line = line.strip()
            if line and not line.startswith("#"):
                ze.add(name_key(line.rstrip("/\\")))
    return ze


def is_target(wd: str, entry: str, ze: set[str]) -> bool:
    """Real folders only (symlinks and junctions are skipped) that are not in 'ze'."""
    full = path.join(wd, entry)
    return (
        path.isdir(full)
        and not path.islink(full)
        and not path.isjunction(full)
        and name_key(entry) not in ze
    )


def find_folders(wd: str, ze: set[str]) -> list[str]:
    """Folders in 'wd' to compress, excluding the ones in 'ze'."""
    return [i for i in listdir(wd) if is_target(wd, i, ze)]


def find_excluded(wd: str, ze: set[str]) -> list[str]:
    """Real folders in 'wd' skipped because they are in 'ze'."""
    return [i for i in listdir(wd) if name_key(i) in ze and is_target(wd, i, set())]


def zipit(wd: str, folders: list[str]) -> list[str]:
    """Compresses each folder in 'folders', located in 'wd'. Returns the ones that failed."""
    failed = []
    for i in folders:
        print(f"-> {i}.zip")
        tmp = path.join(wd, f".{i}.zip-it-tmp")  # make_archive appends ".zip"
        start = perf_counter()
        try:
            make_archive(tmp, "zip", wd, i)
            replace(f"{tmp}.zip", path.join(wd, f"{i}.zip"))
            print(f"\tComplete! ({perf_counter() - start:.1f} s)")
        except Exception as e:
            print(f"\tError: {e}")
            failed.append(i)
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


def run():
    # the folders to compress are the ones next to this script
    fp = path.abspath(__file__)
    wd = path.dirname(fp)
    print("Looking for folders in:", wd)

    # read exceptions file
    ze = set()
    exceptions_file = path.join(wd, "zip-itExceptions.txt")
    if path.exists(exceptions_file):
        ze = read_exceptions(exceptions_file)
        print("zip-itExceptions.txt file found.")

    # list folders to compress
    folders = find_folders(wd, ze)
    if folders:
        print("\nThe following folders will be compressed:")
        for i in folders:
            print(f"-> {i}")
    else:
        print("\nNo folders to compress.")

    # show what the exceptions file excluded
    excluded = find_excluded(wd, ze)
    if excluded:
        print("\nExcluded by zip-itExceptions.txt:")
        for i in excluded:
            print(f"-> {i}")
    unmatched = ze - {name_key(i) for i in excluded}
    if unmatched:
        print("\nWarning: no folder matches these exceptions:")
        for i in sorted(unmatched):
            print(f"-> {i}")

    if folders and confirm("\nDo you want to proceed?"):
        print("\nCompressing:")
        failed = zipit(wd, folders)
        print(f"\nDone: {len(folders) - len(failed)} compressed, {len(failed)} failed.")
        for i in failed:
            print(f"-> {i}")


def main():
    try:
        run()
    except Exception as e:
        print(f"\nUnexpected error: {type(e).__name__}: {e}")
    input("\nPress Enter to finish the program or close this window ")


if __name__ == "__main__":
    main()
