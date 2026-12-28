# Gentle
**Robust yet lenient forced-aligner built on Kaldi. A tool for aligning speech with text.**

## Getting Started

There are three ways to install Gentle.

1. Download the [pre-built Mac application](https://github.com/lowerquality/gentle/releases/latest). This package includes a GUI that will start the server and a browser. It only works on Mac OS.

2. Use the [Docker](https://www.docker.com/) image. Just run ```docker run -P lowerquality/gentle```. This works on all platforms supported by Docker.

3. Download the source code and run ```./install.sh```. Then run ```python3 serve.py``` to start the server. This works on Mac and Linux.

## Using Gentle

By default, the aligner listens at http://localhost:8765. That page has a graphical interface for transcribing audio, viewing results, and downloading data.

There is also a REST API so you can use Gentle in your programs. Here's an example of how to use the API with CURL:

```bash
curl -F "audio=@audio.mp3" -F "transcript=@words.txt" "http://localhost:8765/transcriptions?async=false"
```

If you've downloaded the source code you can also run the aligner as a command line program:

```bash
git clone https://github.com/lowerquality/gentle.git
cd gentle
./install.sh
python3 align.py audio.mp3 words.txt
```

The default behaviour outputs the JSON to stdout.  See `python3 align.py --help` for options.

### Share a transcript with YouTube playback

Choose an audio or video file you have permission to upload, paste the matching
YouTube URL, enter the transcript and click **Align**. The file must follow the
same timeline as the full video, starting at zero. The browser extracts the
video ID and ignores playlist and start-time parameters. Gentle always aligns
the local file. It never fetches media from YouTube.

For a series, enable **Match a file by video ID** and select the files once.
Use names such as `A-bC_dE1234.mp3` or `Episode 3 [A-bC_dE1234].mkv`.
Each URL selects exactly one file, case sensitively. Results open in a new
tab so you can enter the next URL and transcript without reselecting files.
Browsers without the formdata event keep the ordinary upload form.

On the result page, click **Load YouTube video** or an aligned word to connect
to YouTube. Selecting a word seeks to its start. Playback highlights the words
and phones. If the browser blocks playback, press Play in the player. If the
owner disables embedding, use **Watch on YouTube** to open the selected time.

**HTML** downloads just the transcript, alignment and player page.
Share it over HTTP or HTTPS so the player can identify your site. Opening
the file directly still shows the text and links. **Zip includes the source
media** and the original files remain on the Gentle server.

Already have an alignment? From the project root with Gentle installed, replace
the sample ID below with the ID of your video and choose a new output directory.

```bash
python3 -m examples.youtube align.json A-bC_dE1234 share
python3 -m http.server 8000 --bind 127.0.0.1 --directory share
```

Open http://127.0.0.1:8000/ to preview the single file. No model run is needed.

API clients can add an optional 11-character `youtube_id` field to the usual
multipart upload to `/transcriptions`. The field only selects playback on the
HTML page. The JSON, CSV and synchronous response formats stay the same.
