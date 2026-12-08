from os import listdir, path, remove, replace
from shutil import make_archive


def read_exceptions(file: str) -> set[str]:
    """Folder names to exclude: one per line, ignoring blank lines and '#' comments."""
    ze = set()
    with open(file, "r", encoding="utf-8-sig") as fe:
        for line in fe:
            line = line.strip()
            if line and not line.startswith("#"):
                ze.add(line.rstrip("/\\").casefold())
    return ze


def is_target(wd: str, entry: str, ze: set[str]) -> bool:
    """Real folders only (symlinks and junctions are skipped) that are not in 'ze'."""
    full = path.join(wd, entry)
    return (
        path.isdir(full)
        and not path.islink(full)
        and not path.isjunction(full)
        and entry.casefold() not in ze
    )


def find_folders(wd: str, ze: set[str]) -> list[str]:
    """Folders in 'wd' to compress, excluding the ones in 'ze'."""
    return [i for i in listdir(wd) if is_target(wd, i, ze)]


def zipit(wd: str, folders: list[str]):
    """This function compresses each folder in 'folders', located in 'wd'."""
    for i in folders:
        print(f"-> {i}.zip")
        tmp = path.join(wd, f"{i}.tmp")  # make_archive appends ".zip"
        try:
            make_archive(tmp, "zip", wd, i)
            replace(f"{tmp}.zip", path.join(wd, f"{i}.zip"))
            print("\tComplete!")
        except Exception as e:
            print(f"\tError: {e}")
        finally:
            if path.exists(f"{tmp}.zip"):
                remove(f"{tmp}.zip")


def confirm(question: str) -> bool:
    """Asks a yes/no question. An empty answer means yes."""
    while True:
        answer = input(f"{question} [Y/n] ").strip().lower()
        if answer in ("", "y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please answer 'y' or 'n'.")


def main():
    # get file working directory
    fp = path.abspath(__file__)
    wd = path.dirname(fp)
    print("Current working directory:", wd)

    # read exceptions file
    ze = set()
    exceptions_file = path.join(wd, "zip-itExceptions.txt")
    if path.exists(exceptions_file):
        ze = read_exceptions(exceptions_file)
        print("zip-itExceptions.txt file found.")

    # list folders to compress
    folders = find_folders(wd, ze)
    if not folders:
        print("\nNo folders to compress.")
    else:
        print("\nThe following folders will be compressed:")
        for i in folders:
            print(f"-> {i}")

        if confirm("\nDo you want to proceed?"):
            print("\nCompressing:")
            zipit(wd, folders)

    # finish
    input("\nPress Enter to finish the program or close this window ")


if __name__ == "__main__":
    main()
