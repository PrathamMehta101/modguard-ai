from unittest.mock import MagicMock, patch

import pytest

from app.services.youtube_service import YouTubeAPIError, fetch_channel_comments


def _mock_response(status_code: int, json_data: dict | None = None, text: str = "") -> MagicMock:
    resp = MagicMock()
    resp.status_code = status_code
    resp.json.return_value = json_data or {}
    resp.text = text
    return resp


def test_fetch_channel_comments_paginated() -> None:
    responses = [
        # 1. channels
        _mock_response(
            200,
            {"items": [{"contentDetails": {"relatedPlaylists": {"uploads": "UU123"}}}]},
        ),
        # 2. playlistItems
        _mock_response(
            200,
            {"items": [{"contentDetails": {"videoId": "vid_1"}}]},
        ),
        # 3. commentThreads page 1
        _mock_response(
            200,
            {
                "nextPageToken": "page2",
                "items": [
                    {
                        "snippet": {
                            "topLevelComment": {
                                "id": "c1",
                                "snippet": {
                                    "authorDisplayName": "Alice",
                                    "textDisplay": "Great video!",
                                    "publishedAt": "2026-01-01T00:00:00Z",
                                },
                            }
                        }
                    }
                ],
            },
        ),
        # 4. commentThreads page 2
        _mock_response(
            200,
            {
                "items": [
                    {
                        "snippet": {
                            "topLevelComment": {
                                "id": "c2",
                                "snippet": {
                                    "authorDisplayName": "Bob",
                                    "textDisplay": "Thanks!",
                                    "publishedAt": "2026-01-02T00:00:00Z",
                                },
                            }
                        }
                    }
                ],
            },
        ),
    ]

    with (
        patch("app.services.youtube_service.settings.youtube_api_key", "test-key"),
        patch("httpx.Client.get", side_effect=responses),
    ):
        comments = fetch_channel_comments(max_videos=1, max_pages_per_video=2)

    assert len(comments) == 2
    assert comments[0]["youtube_comment_id"] == "c1"
    assert comments[1]["youtube_comment_id"] == "c2"


def test_missing_api_key_raises_error() -> None:
    with patch("app.services.youtube_service.settings.youtube_api_key", ""):
        with pytest.raises(YouTubeAPIError):
            fetch_channel_comments()
