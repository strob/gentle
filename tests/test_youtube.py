import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from gentle import Transcription
from serve import TranscriptionsController, write_alignment_page


class YouTubeAlignment(unittest.TestCase):
    def test_invalid_input_does_not_start_a_job(self):
        transcriber = Mock()
        controller = TranscriptionsController(transcriber)
        for ids in ([], [b''], [b'bad link'], [b'01234567890\n'],
                    [b'A-bC_dE1234', b'01234567890']):
            with self.subTest(ids=ids):
                request = Mock(args={b'audio': [b'upload'], b'youtube_id': ids})
                controller.render_POST(request)
                request.setResponseCode.assert_called_once_with(400)
        transcriber.next_id.assert_not_called()

    @patch('serve.threads.deferToThreadPool')
    def test_id_reaches_the_job_and_progress_page(self, enqueue):
        with tempfile.TemporaryDirectory() as data_dir:
            transcriber = Mock(data_dir=data_dir)
            transcriber.next_id.return_value = '12345678'
            request = Mock(args={b'audio': [b'upload'], b'youtube_id': [b'A-bC_dE1234']})
            TranscriptionsController(transcriber).render_POST(request)
            request.setResponseCode.assert_called_once_with(302)
            self.assertEqual(enqueue.call_args[1]['youtube_id'], 'A-bC_dE1234')
            page = Path(data_dir, 'transcriptions', '12345678', 'index.html').read_text()
            self.assertIn('var YOUTUBE_ID="A-bC_dE1234";', page)
            self.assertIn('var INLINE_JSON;', page)

    def test_result_is_self_contained_and_preserves_transcript(self):
        result = Transcription('var YOUTUBE_ID; </script> & <hello> \u2028', [])
        with tempfile.TemporaryDirectory() as directory:
            for video in (None, 'A-bC_dE1234'):
                with self.subTest(video=video):
                    write_alignment_page(directory, video, result)
                    page = Path(directory, 'index.html').read_text(encoding='utf-8')
                    self.assertIn('var YOUTUBE_ID=%s;' % json.dumps(video), page)
                    self.assertEqual(page.count('</script>'), 1)
                    inline = page.split('var INLINE_JSON=', 1)[1]
                    data, _ = json.JSONDecoder().raw_decode(inline)
                    self.assertEqual(data, json.loads(result.to_json()))
                    self.assertNotIn('youtube_id', data)
