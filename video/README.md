# Make a branded episode video

The local renderer combines episode audio with the existing Taking Stock logo, a WhyDRS.org label, and a small waveform driven by the audio. It keeps the logo still and doesn't animate or highlight words. The output is a 1280×720 MP4 with H.264 video and AAC audio. It does not publish or upload anything.

Install Python 3.9+ and [FFmpeg](https://ffmpeg.org/download.html) with `libx264`, `drawtext`, and a system font. From the repository root:

```sh
python3 scripts/render-video.py /path/to/episode.mp3 /path/to/episode.mp4
```

Use a recording approved for public release. Play the exported file, check that the end of the recording is intact, and add reviewed captions as a separate track or in the publisher's caption editor. Only publish after confirming the recording, captions, and artwork are cleared for use on that channel. Don't commit the rendered video or raw audio to this repository.
