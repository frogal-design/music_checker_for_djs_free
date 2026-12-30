"""Finds duplicate songs and songs with missing info. Never changes your music."""
import csv
import hashlib
from collections import defaultdict
from pathlib import Path
from tkinter import Tk, filedialog

from mutagen import File as read_audio

TYPES = {".mp3", ".m4a", ".flac", ".ogg", ".opus", ".wma", ".wav", ".aac", ".aiff"}
FIELDS = ("title", "artist", "album")


def fingerprint(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def song_info(path):
    """Return (tags, length in seconds)."""
    audio = read_audio(path, easy=True)
    if audio is None:
        raise ValueError("format not recognised")
    tags = {}
    for field in FIELDS:
        value = audio.get(field)
        tags[field] = str(value[0]).strip() if value else ""
    return tags, getattr(audio.info, "length", 0)


def main():
    window = Tk()
    window.withdraw()
    chosen = filedialog.askdirectory(title="Choose your music folder")
    window.destroy()
    if not chosen:
        return

    rows = []
    identical = defaultdict(list)
    same_song = defaultdict(list)
    count = 0

    for path in sorted(Path(chosen).rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TYPES or path.name.startswith("._"):
            continue
        count += 1
        print(f"Checking {count}", end="\r")
        try:
            identical[fingerprint(path)].append(path)
        except OSError as error:
            rows.append(("Could not open", "", str(path), str(error)))
            continue
        try:
            tags, length = song_info(path)
        except Exception as error:
            rows.append(("Could not read info", "", str(path), str(error)))
            continue
        missing = [field for field in FIELDS if not tags[field]]
        if missing:
            rows.append(("Missing info", "", str(path), "No " + ", ".join(missing)))
        if tags["title"] and tags["artist"]:
            key = (tags["artist"].casefold(), tags["title"].casefold())
            same_song[key].append((length, path))

    group = 0
    exact_sets = []
    for paths in identical.values():
        if len(paths) > 1:
            group += 1
            exact_sets.append(set(paths))
            rows += [("Exact duplicate", group, str(p), "Identical file") for p in paths]

    for songs in same_song.values():
        songs.sort()
        clusters = []
        for length, path in songs:
            # Same artist and title, with lengths within 3 seconds
            if clusters and length - clusters[-1][-1][0] <= 3:
                clusters[-1].append((length, path))
            else:
                clusters.append([(length, path)])
        for cluster in clusters:
            paths = {p for _, p in cluster}
            if len(paths) > 1 and not any(paths <= s for s in exact_sets):
                group += 1
                rows += [("Possible duplicate", group, str(p),
                          f"{int(sec // 60)}:{int(sec % 60):02d}") for sec, p in cluster]

    report = Path(__file__).with_name("music_report.csv")
    with open(report, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(("Problem", "Duplicate group", "File", "Details"))
        writer.writerows(rows)

    print(f"\nChecked {count} songs and found {group} duplicate groups.")
    print(f"Report saved to: {report}")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("Something went wrong:", error)
    input("Press Enter to close.")
