# Bad Apple!! Wrapped

[**Play the Wrapped edition**](https://jaxsondez93-arch.github.io/bad-apple-wrapped/)

A Spotify Wrapped–inspired web player for *Bad Apple!! feat. nomico*. Five story cards stay in sync with the credits-free film and its original soundtrack. Use the cards at the top to jump between chapters, or scrub the video normally.

The stats describe the film, not Spotify listening history. The frame count is measured from the published cut. Light share is the percentage of sampled pixels at or above middle gray. Peak motion is the five-second window with the most pixels crossing that threshold between frames, sampled at 72×54.

## Run or rebuild

Host these files on GitHub Pages or any static server with HTTP byte-range support. The site needs no build step or external JavaScript libraries.

To regenerate the MP4, cover, and stats from the 1444×1080 Bad Apple source, install Python 3 and FFmpeg and run `python3 make_wrapped.py badapple.mp4`.

Unofficial fan project, not affiliated with Spotify. Original video and music: *Bad Apple!! feat. nomico*.
