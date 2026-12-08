# zip-it!

A single small Python script that compresses each folder in a directory into its own `.zip` file. Put it next to the folders you want to compress, run it, and answer one question. It uses only Python's built-in modules, so there is nothing to install.

For example, a directory containing the folders `Documents` and `Photos` ends up with `Documents.zip` and `Photos.zip` next to them.

## Requirements

- Python 3.12 or later (standard library only).
- Windows, macOS or Linux.

## Usage

1. Download `zip_it.py` and put a copy of it in the directory that contains the folders you want to compress. Running it through a symbolic link is not supported.
2. Run it with `python zip_it.py`, or by double-clicking it where your system allows.
3. Review the list of folders. Press Enter (or type `y`) to proceed, or `n` to cancel.
4. When it finishes, it shows how many folders were compressed and how many failed. The window stays open until you press Enter, so you can read the result even if you launched it by double-clicking.

Example session:

```
Looking for folders in: C:\Users\you\Projects
zip_it_exceptions.txt file found.

The following folders will be compressed:
-> Documents
-> Photos

Excluded by zip_it_exceptions.txt:
-> node_modules

Warning: no folder matches these exceptions:
-> backups

Do you want to proceed? [Y/n]

Compressing:
-> Documents.zip
	Complete! (0.0 s)
-> Photos.zip
	Complete! (0.0 s)

Done: 2 compressed, 0 failed.

Press Enter to finish the program or close this window
```

## How it behaves

**What is compressed**

- Each folder directly inside the script's directory is compressed to `<folder>.zip`, next to the folder. Folders are processed in alphabetical order, ignoring case.
- Individual files are not compressed.
- Hidden folders (for example `.git`) are compressed too.
- Symbolic links and junctions in the script's directory are skipped.

**Existing zips and failures**

- Existing `<folder>.zip` files are overwritten on each run. The new zip is built under a temporary name and replaces the old one only if it completes, so a failed run keeps the previous zip.
- The temporary file is named `.<folder>.zit.zip`. If the program is killed abruptly (for example, a power loss), it can be left behind and can be safely deleted.
- If one folder fails, the rest are still compressed, and the failed ones are listed at the end.

**Cancelling**

- Answer `n` at the question, or press Ctrl+C or Ctrl+D (Ctrl+Z and Enter on Windows) at any point.
- Zips that are already finished stay in place. The folder being compressed at that moment keeps its previous zip, if it had one.

**Output**

- The time taken is shown for each folder.
- If your terminal cannot display some characters in a folder name, they are shown escaped (for example `\u65e5`). The folder itself is compressed normally.

## Exceptions

To leave some folders out, create a file named `zip_it_exceptions.txt` in the same folder as `zip_it.py`, with the names of the folders to exclude, one per line.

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

## Limitations

- A folder that contains a file dated before 1980 cannot be compressed (a limit of the zip format as used here). It is reported as failed and the other folders are not affected.
- Symbolic links inside the folders being compressed are not followed: a link to a folder is stored as an empty folder, a link to a file is stored as a copy of the file it points to, and broken links are left out. No warning is shown.
- There is no progress indicator while a folder is being compressed, so very big folders can take a long time with no feedback.

## Tests

Only needed if you modify the script. They are in the repository (`test_zip_it.py`) and are not needed to use `zip_it.py`. From the repository folder, run:

```
python -m unittest -v
```

They also run automatically on GitHub for Windows, macOS and Linux.

## License

GNU General Public License v3.0. See [LICENSE](LICENSE).

## Use at your own risk!

- It only compresses folders, not individual files in the directory.
- Not recommended for very big/heavy folders.
- For the love of God, be careful.
