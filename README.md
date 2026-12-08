# zip-it!

Individually compress the folders located next to `zip_it.py` to "zip". Using the power of Python built-in modules.

## Requirements

- Python 3.12 or later (only the standard library is used, nothing to install).
- Works on any operating system.

## Instructions

1. Download `zip_it.py` and place it in the directory where the folders you want to compress are located. Use a real copy of the file in each directory: running it through a symbolic link is not supported.
2. Execute `zip_it.py`.
3. The program lists the folders it will compress (and the ones excluded, if any) and asks you if you want to proceed. Press Enter or answer `y` to continue, or `n` to cancel.
4. When it finishes, it shows how many folders were compressed and how many failed.

Each folder is compressed to `<folder>.zip`, next to the folder, and the time it took is shown.

## How it behaves

- Hidden folders (for example `.git`) are compressed too.
- Symbolic links and junctions in the directory itself are skipped.
- Symbolic links inside the folders being compressed are not followed: a link to a folder is stored as an empty folder, a link to a file is stored as a copy of the file it points to, and broken links are left out. No warning is shown.
- Existing `<folder>.zip` files are overwritten on each run. The new zip is built under a temporary name and replaces the old one only if it completes, so a failed run keeps the previous zip.
- The temporary file is named `.<folder>.zit.zip`. If the program is killed abruptly (for example, a power loss), it can be left behind and can be safely deleted.
- If one folder fails, the rest are still compressed, and the failed ones are listed at the end.
- There is no progress indicator while a folder is being compressed.

## Exceptions

Optionally, a `zip_it_exceptions.txt` file can be created in the same folder as `zip_it.py`, with the names of the folders you want to exclude from compression, one per line.

- Names are matched ignoring upper/lower case and differences in how accented characters are encoded.
- Leading/trailing spaces and a trailing `/` or `\` are ignored.
- Blank lines are ignored, and lines starting with `#` are comments (so a folder whose name starts with `#` cannot be excluded).
- The file must be saved as UTF-8.
- Before asking for confirmation, the program shows which folders were excluded and warns about entries that do not match any folder (for example, because of a typo).

Example:

```
# Backups I do not want to compress
Backups
node_modules
```

## Tests

Only needed if you modify the script. They are in the repository (`test_zip_it.py`) and are not needed to use `zip_it.py`. From the repository folder, run:

```
python -m unittest -v
```

They also run automatically on GitHub for Windows, macOS and Linux.

## Use at your own risk!
- It only compresses folders, not individual files in the directory.
- Not recommended for very big/heavy folders.
- For the love of God, be careful.
