import unittest

from app.services.transcript import extract_video_id


class ExtractVideoIdTests(unittest.TestCase):
    def test_extracts_supported_youtube_url_forms(self) -> None:
        video_id = "dQw4w9WgXcQ"
        urls = (
            f"https://www.youtube.com/watch?v={video_id}&list=playlist",
            f"https://youtu.be/{video_id}?si=share",
            f"https://www.youtube.com/shorts/{video_id}",
            f"https://www.youtube.com/embed/{video_id}",
            f"https://www.youtube.com/live/{video_id}",
        )

        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(extract_video_id(url), video_id)

    def test_rejects_non_youtube_and_malformed_urls(self) -> None:
        urls = (
            "https://example.com/watch?v=dQw4w9WgXcQ",
            "https://youtube.com/watch?v=short",
            "not a URL",
        )

        for url in urls:
            with self.subTest(url=url):
                self.assertIsNone(extract_video_id(url))


if __name__ == "__main__":
    unittest.main()
