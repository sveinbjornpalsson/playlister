# Playlister

A lightweight music playlist server that turns a folder of MP3s into a web-based player.

![Playlister Screenshot](screenshot.png)

## Features

- Clean, modern web player UI
- Play/pause, next/previous, shuffle
- Interactive progress bar with seeking
- Volume control
- Reads ID3 metadata (artist, title) from MP3 files
- Auto-detects album art (cover.jpg, artwork.png, etc.)
- Dynamically reads folder contents (no restart needed when adding tracks)
- Docker-ready for easy deployment

## Quick Start

### Using Docker (recommended)

```bash
docker run -p 8080:8080 -v /path/to/your/music:/music ghcr.io/sveinbjornpalsson/playlister
```

Then open http://localhost:8080

### Using Docker Compose

```yaml
services:
  playlister:
    image: ghcr.io/sveinbjornpalsson/playlister
    ports:
      - "8080:8080"
    volumes:
      - /path/to/your/music:/music
```

### Building locally

```bash
git clone https://github.com/sveinbjornpalsson/playlister.git
cd playlister
docker build -t playlister .
docker run -p 8080:8080 -v /path/to/your/music:/music playlister
```

### Running without Docker

```bash
pip install flask mutagen gunicorn
MUSIC_DIR=/path/to/your/music python server.py
```

## Configuration

| Environment Variable | Default | Description |
|---------------------|---------|-------------|
| `MUSIC_DIR` | `/music` | Path to the folder containing MP3 files |
| `PORT` | `8080` | Port to listen on |

## Music Folder Setup

Put your MP3 files in a folder:

```
my-playlist/
├── 01 - First Song.mp3
├── 02 - Second Song.mp3
├── 03 - Third Song.mp3
└── cover.jpg          # Optional album art
```

Supported cover art filenames:
- `cover.jpg`, `cover.png`
- `folder.jpg`, `folder.png`
- `artwork.jpg`, `artwork.png`
- `album.jpg`, `album.png`
- `front.jpg`, `front.png`

## Static HTML Generator

Want a static HTML file instead of running a server? Use the standalone generator:

```bash
python playlister.py /path/to/music
```

This creates an `index.html` in your music folder that you can open directly in a browser or host on any static file server.

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| Space | Play/Pause |
| ← | Previous track |
| → | Next track |
| ↑ | Volume up |
| ↓ | Volume down |

## License

MIT License - see [LICENSE](LICENSE)
