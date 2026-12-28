"""Publish an existing Gentle alignment without distributing the recording."""
import argparse
from pathlib import Path

from gentle import Transcription
from serve import write_alignment_page, YOUTUBE_ID


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('alignment', help='path to align.json')
    parser.add_argument('video_id', help='11-character YouTube video ID')
    parser.add_argument('directory', type=Path, help='new output directory')
    args = parser.parse_args()
    if not YOUTUBE_ID.fullmatch(args.video_id):
        parser.error('Expected an 11-character YouTube video ID')
    result = Transcription.from_jsonfile(args.alignment)
    args.directory.mkdir()
    write_alignment_page(str(args.directory), args.video_id, result)
    print(args.directory / 'index.html')


if __name__ == '__main__':
    main()
