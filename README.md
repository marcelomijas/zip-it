# zip-it!

Individually compress the folders located next to `zip-it.py` to "zip". Using the power of Python built-in modules.

## Requirements

- Python 3.14 or later (only the standard library is used, nothing to install).
- Works on any operating system.

## Instructions

1. Download `zip-it.py` and place it in the directory where the folders you want to compress are located.
2. Execute `zip-it.py`.
3. The program lists the folders it will compress and asks you if you want to proceed.

Each folder is compressed to `<folder>.zip`, next to the folder.

## How it behaves

- Hidden folders (for example `.git`) are compressed too.
- Symbolic links and junctions are skipped.
- Existing `<folder>.zip` files are overwritten on each run. The new zip is built under a temporary name and replaces the old one only if it completes, so a failed run keeps the previous zip.

## Exceptions

Optionally, a `zip-itExceptions.txt` file can be created in the same folder as `zip-it.py`, with the names of the folders you want to exclude from compression, one per line.

- Names are matched ignoring upper/lower case.
- Leading/trailing spaces and a trailing `/` or `\` are ignored.
- Blank lines are ignored, and lines starting with `#` are comments (so a folder whose name starts with `#` cannot be excluded).
- The file must be saved as UTF-8.

Example:

```
# Backups I do not want to compress
Backups
node_modules
```

## Use at your own risk!
- It only compresses folders, not individual files in the directory.
- Not recommended for very big/heavy folders.
- For the love of God, be careful.
