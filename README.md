# FileAudit

A small, read-only CLI for checking a folder before a cleanup or backup. It finds files with identical content, lists the largest files, and summarizes space used by extension. It never deletes or changes the scanned files.

Requires Python 3.10 or newer; no packages to install.

## Run

```powershell
python -m fileaudit "C:\Users\you\Downloads"
python -m fileaudit . --top 20 --min-size-mb 10
python -m fileaudit . --format json --output audit.json
```

Run these commands from the `fileaudit` repository folder, or install locally with `python -m pip install -e .` and use `fileaudit` from anywhere.

`--min-size-mb` controls which files appear in the large-file list. Duplicate detection still checks all file sizes. FileAudit skips symbolic links and `.git` directories, and reports files it cannot read. Duplicate groups are based on SHA-256 content hashes, not names.

## Tests

```powershell
python -m unittest discover -s fileaudit/tests -v
```

## GitHub

Create an empty repository, then from this folder:

```powershell
git init
git add .
git commit -m "Add FileAudit CLI"
git branch -M main
git remote add origin https://github.com/YOUR_NAME/fileaudit.git
git push -u origin main
```

