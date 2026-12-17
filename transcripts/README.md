# Episode transcripts

This directory is for human-reviewed text and captions, not audio or an automatic publishing queue. Keep one folder per episode, such as `transcripts/2025-01-15/`, with `transcript.md` and `captions.vtt`. Link to the reviewed transcript from the episode notes.

## Make a draft locally

Install Python 3.9+, [FFmpeg](https://ffmpeg.org/download.html), and a recent [whisper.cpp](https://github.com/ggml-org/whisper.cpp) build. Use a compatible model you have already downloaded. For English, start with a model such as `ggml-base.en.bin`; for multilingual audio, use a multilingual model with `--language auto` or the appropriate language code. The script works on a local file and does not send recordings anywhere.

Run from the repository root with an authorized recording:

```sh
python3 scripts/transcribe-episode.py /path/to/episode.mp3 2025-01-15 \
  --model /path/to/ggml-base.en.bin --output "$HOME/taking-stock-drafts"
```

If the executable is not on your PATH, add `--whisper /path/to/whisper-cli`. The script writes both files in the episode folder under your chosen output directory and refuses to overwrite an existing draft. Use another output directory for a fresh attempt.

## Review before publication

- Listen while checking the text and captions. Fix names, acronyms, numbers, and timing. Mark truly unclear audio rather than guessing.
- Add verified speaker labels and useful sound descriptions. The script does not identify speakers.
- Remove anything the public recording or publication agreement doesn't cover. Don't commit private source audio, model weights, raw drafts, or nonpublic notes.
- Keep corrections synchronized in the Markdown and captions. Remove the draft notice after review, then propose the reviewed files in a pull request so listeners can suggest corrections.
