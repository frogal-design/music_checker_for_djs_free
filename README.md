# music_checker_for_djs_free

A Python script that finds duplicate songs and songs with missing title, artist, or album information, then saves a CSV report. It never changes your music files.

## Setup

1. Install Python 3 from [python.org](https://www.python.org/).
2. Install the required package:

   ```bash
   pip install mutagen
   ```

   On macOS, use `pip3` if needed.

## How to use

Run the script:

```bash
python music_checker.py
```

On macOS, use `python3` if needed. Choose your music folder when prompted. The report, `music_report.csv`, is saved next to the script.

## What the report shows

- **Exact duplicate:** identical files.
- **Possible duplicate:** same artist and title, with a similar length. Listen before deleting.
- **Missing info:** no title, artist, or album.
- **Could not open / Could not read info:** files the script could not check.
