#!/usr/bin/env python3
"""
Playlister - Generate a playlist website from a folder of music files.

Usage:
    python playlister.py <music_folder> [output.html]

If output file is not specified, creates 'index.html' in the music folder.

Requires: mutagen (pip install mutagen) for ID3 metadata extraction.
"""

import sys
import json
from pathlib import Path

# Try to import mutagen for ID3 tag reading
try:
    from mutagen.easyid3 import EasyID3
    from mutagen.mp3 import MP3
    HAS_MUTAGEN = True
except ImportError:
    HAS_MUTAGEN = False

# Supported audio extensions
AUDIO_EXTENSIONS = {'.mp3'}

# Cover image filenames to look for (in order of preference)
COVER_FILENAMES = [
    'cover.jpg', 'cover.png', 'cover.jpeg',
    'folder.jpg', 'folder.png', 'folder.jpeg',
    'artwork.jpg', 'artwork.png', 'artwork.jpeg',
    'album.jpg', 'album.png', 'album.jpeg',
    'front.jpg', 'front.png', 'front.jpeg',
]


def find_cover_image(folder: Path) -> str | None:
    """Find a cover image in the folder."""
    for filename in COVER_FILENAMES:
        cover_path = folder / filename
        if cover_path.exists():
            return filename

    # Also check for any image file starting with 'cover' or 'album'
    for pattern in ['cover*', 'album*', 'artwork*', 'front*']:
        for ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
            matches = list(folder.glob(f'{pattern}{ext}'))
            if matches:
                return matches[0].name

    return None


def get_track_metadata(filepath: Path) -> dict:
    """Extract artist and title from ID3 tags, fall back to filename."""
    artist = None
    title = None

    if HAS_MUTAGEN:
        try:
            audio = EasyID3(filepath)
            artist = audio.get('artist', [None])[0]
            title = audio.get('title', [None])[0]
        except Exception:
            pass  # Fall back to filename parsing

    # Fall back to filename if no metadata
    if not title:
        name = filepath.stem
        # Remove common prefixes like "01 - " or "01. "
        if len(name) > 3 and name[:2].isdigit():
            if name[2] in ' -._':
                name = name[3:].lstrip(' -._')
            elif name[2].isdigit() and len(name) > 4 and name[3] in ' -._':
                name = name[4:].lstrip(' -._')
        title = name or filepath.stem

    return {'artist': artist, 'title': title}


def get_audio_files(folder: Path) -> list[dict]:
    """Get all audio files in the folder, sorted by name."""
    files = []
    for ext in AUDIO_EXTENSIONS:
        files.extend(folder.glob(f'*{ext}'))
        files.extend(folder.glob(f'*{ext.upper()}'))

    # Sort files naturally (handles numbered tracks)
    files = sorted(set(files), key=lambda f: f.name.lower())

    # Create track list
    tracks = []
    for f in files:
        metadata = get_track_metadata(f)

        # Format display name: "Artist - Title" or just "Title"
        if metadata['artist']:
            display_name = f"{metadata['artist']} - {metadata['title']}"
        else:
            display_name = metadata['title']

        tracks.append({
            'path': f.name,
            'name': display_name,
            'artist': metadata['artist'] or '',
            'title': metadata['title']
        })

    return tracks


def generate_html(template: str, title: str, tracks: list[dict], cover_image: str | None) -> str:
    """Generate the final HTML by replacing template placeholders."""

    # Generate cover HTML
    if cover_image:
        cover_html = f'<img src="{cover_image}" alt="Album Art" class="album-art">'
    else:
        cover_html = '<div class="album-art-placeholder">♪</div>'

    # Replace placeholders
    html = template.replace('{{TITLE}}', title)
    html = html.replace('{{PLAYLIST_DATA}}', json.dumps(tracks, ensure_ascii=False))
    html = html.replace('{{COVER_HTML}}', cover_html)

    return html


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        print("Error: Please provide a music folder path.")
        sys.exit(1)

    music_folder = Path(sys.argv[1]).resolve()

    if not music_folder.exists():
        print(f"Error: Folder not found: {music_folder}")
        sys.exit(1)

    if not music_folder.is_dir():
        print(f"Error: Not a directory: {music_folder}")
        sys.exit(1)

    # Determine output path
    if len(sys.argv) >= 3:
        output_path = Path(sys.argv[2])
        if not output_path.is_absolute():
            output_path = music_folder / output_path
    else:
        output_path = music_folder / 'index.html'

    # Find template file (look in script directory)
    script_dir = Path(__file__).parent
    template_path = script_dir / 'template.html'

    if not template_path.exists():
        print(f"Error: Template file not found: {template_path}")
        sys.exit(1)

    # Read template
    template = template_path.read_text(encoding='utf-8')

    # Get audio files
    tracks = get_audio_files(music_folder)

    if not tracks:
        print(f"Warning: No audio files found in {music_folder}")
        print(f"Supported formats: {', '.join(AUDIO_EXTENSIONS)}")
    else:
        print(f"Found {len(tracks)} track(s)")
        if HAS_MUTAGEN:
            print("Reading ID3 metadata...")
        else:
            print("Note: Install 'mutagen' for ID3 metadata support (pip install mutagen)")

    # Find cover image
    cover_image = find_cover_image(music_folder)
    if cover_image:
        print(f"Found cover art: {cover_image}")
    else:
        print("No cover art found (will use placeholder)")

    # Generate HTML
    title = music_folder.name
    html = generate_html(template, title, tracks, cover_image)

    # Write output
    output_path.write_text(html, encoding='utf-8')
    print(f"Created: {output_path}")
    print(f"\nOpen in browser or serve with: python -m http.server -d \"{music_folder}\"")


if __name__ == '__main__':
    main()
