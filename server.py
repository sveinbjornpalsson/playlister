#!/usr/bin/env python3
"""
Playlister Server - Dynamically serves a music playlist from a folder.

The server reads the music folder on each request, so changes to the
folder (adding/removing tracks, updating cover art) are reflected immediately.

Environment variables:
    MUSIC_DIR: Path to the music folder (default: /music)
    PORT: Port to listen on (default: 8080)
"""

import os
import json
from pathlib import Path
from flask import Flask, send_from_directory, Response

# Try to import mutagen for ID3 tag reading
try:
    from mutagen.easyid3 import EasyID3
    HAS_MUTAGEN = True
except ImportError:
    HAS_MUTAGEN = False

app = Flask(__name__)

# Configuration
MUSIC_DIR = Path(os.environ.get('MUSIC_DIR', '/music'))
AUDIO_EXTENSIONS = {'.mp3'}
COVER_FILENAMES = [
    'cover.jpg', 'cover.png', 'cover.jpeg',
    'folder.jpg', 'folder.png', 'folder.jpeg',
    'artwork.jpg', 'artwork.png', 'artwork.jpeg',
    'album.jpg', 'album.png', 'album.jpeg',
    'front.jpg', 'front.png', 'front.jpeg',
]


def find_cover_image() -> str | None:
    """Find a cover image in the music folder."""
    for filename in COVER_FILENAMES:
        if (MUSIC_DIR / filename).exists():
            return filename

    for pattern in ['cover*', 'album*', 'artwork*', 'front*']:
        for ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
            matches = list(MUSIC_DIR.glob(f'{pattern}{ext}'))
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
            pass

    if not title:
        name = filepath.stem
        if len(name) > 3 and name[:2].isdigit():
            if name[2] in ' -._':
                name = name[3:].lstrip(' -._')
            elif name[2].isdigit() and len(name) > 4 and name[3] in ' -._':
                name = name[4:].lstrip(' -._')
        title = name or filepath.stem

    return {'artist': artist, 'title': title}


def get_tracks() -> list[dict]:
    """Get all audio files in the music folder."""
    files = []
    for ext in AUDIO_EXTENSIONS:
        files.extend(MUSIC_DIR.glob(f'*{ext}'))
        files.extend(MUSIC_DIR.glob(f'*{ext.upper()}'))

    files = sorted(set(files), key=lambda f: f.name.lower())

    tracks = []
    for f in files:
        metadata = get_track_metadata(f)
        if metadata['artist']:
            display_name = f"{metadata['artist']} - {metadata['title']}"
        else:
            display_name = metadata['title']

        tracks.append({
            'path': f'music/{f.name}',
            'name': display_name,
            'artist': metadata['artist'] or '',
            'title': metadata['title']
        })

    return tracks


def get_template() -> str:
    """Load the HTML template."""
    template_path = Path(__file__).parent / 'template.html'
    return template_path.read_text(encoding='utf-8')


@app.route('/')
def index():
    """Serve the dynamically generated playlist page."""
    template = get_template()
    tracks = get_tracks()
    cover_image = find_cover_image()

    # Generate cover HTML
    if cover_image:
        cover_html = f'<img src="music/{cover_image}" alt="Album Art" class="album-art">'
    else:
        cover_html = '<div class="album-art-placeholder">♪</div>'

    # Replace placeholders
    html = template.replace('{{TITLE}}', MUSIC_DIR.name or 'Playlist')
    html = html.replace('{{PLAYLIST_DATA}}', json.dumps(tracks, ensure_ascii=False))
    html = html.replace('{{COVER_HTML}}', cover_html)

    return Response(html, mimetype='text/html')


@app.route('/music/<path:filename>')
def serve_music(filename):
    """Serve music files and cover art from the music directory."""
    # Security: prevent path traversal attacks
    requested_path = (MUSIC_DIR / filename).resolve()
    if not requested_path.is_relative_to(MUSIC_DIR.resolve()):
        return Response('Forbidden', status=403)

    if not requested_path.exists():
        return Response('Not found', status=404)

    return send_from_directory(MUSIC_DIR, filename)


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    print(f"Serving music from: {MUSIC_DIR}")
    print(f"Listening on port: {port}")
    if not HAS_MUTAGEN:
        print("Note: Install 'mutagen' for ID3 metadata support")
    app.run(host='0.0.0.0', port=port, debug=False)
