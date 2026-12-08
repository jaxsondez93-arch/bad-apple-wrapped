# Bad Apple!! Wrapped

[**Play the Wrapped edition**](https://jaxsondez93-arch.github.io/bad-apple-wrapped/)

Every frame of *Bad Apple!! feat. nomico* is rebuilt as a mosaic of 1,800 miniature Wrapped recap cards. The MP4 has the cards baked in and plays the original soundtrack without the end credits. The web player adds a chapter index; the cards at the top jump between chapters.

The stats describe the source film, not Spotify listening history. Light share is the percentage of sampled source pixels at or above middle gray. Peak motion is the five-second window with the most pixels crossing that threshold between frames, sampled at 72×54.

## Run or rebuild

Host these files on GitHub Pages or any static server with HTTP byte-range support. The site needs no build step or external JavaScript libraries.

To regenerate the MP4, cover, and stats from the 1444×1080 Bad Apple source, install Python 3 with Pillow, FFmpeg with `libopenh264`, and Fontconfig, then run `python3 make_wrapped.py badapple.mp4`.

Unofficial fan project, not affiliated with Spotify. Original video and music: *Bad Apple!! feat. nomico*.
