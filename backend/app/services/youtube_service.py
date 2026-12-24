from datetime import datetime
from typing import Any

import httpx

from app.core.config import settings

YOUTUBE_API_BASE = "https://www.googleapis.com/youtube/v3"


class YouTubeAPIError(RuntimeError):
    """Raised when a YouTube Data API request fails."""


def _get_uploads_playlist_id(client: httpx.Client, handle: str, api_key: str) -> str:
    resp = client.get(
        f"{YOUTUBE_API_BASE}/channels",
        params={"part": "contentDetails", "forHandle": handle, "key": api_key},
    )
    if resp.status_code != 200:
        raise YouTubeAPIError(f"Failed to resolve channel '{handle}': HTTP {resp.status_code}")

    items = resp.json().get("items", [])
    if not items:
        raise YouTubeAPIError(f"Channel '{handle}' not found.")

    return items[0]["contentDetails"]["relatedPlaylists"]["uploads"]


def _get_recent_video_ids(
    client: httpx.Client, playlist_id: str, api_key: str, max_videos: int = 5
) -> list[str]:
    resp = client.get(
        f"{YOUTUBE_API_BASE}/playlistItems",
        params={
            "part": "contentDetails",
            "playlistId": playlist_id,
            "maxResults": max_videos,
            "key": api_key,
        },
    )
    if resp.status_code != 200:
        raise YouTubeAPIError(f"Failed to fetch channel videos: HTTP {resp.status_code}")

    return [
        item["contentDetails"]["videoId"]
        for item in resp.json().get("items", [])
        if "contentDetails" in item and "videoId" in item["contentDetails"]
    ]


def _fetch_video_comments(
    client: httpx.Client,
    video_id: str,
    api_key: str,
    max_pages: int = 2,
    per_page: int = 50,
) -> list[dict[str, Any]]:
    comments: list[dict[str, Any]] = []
    page_token: str | None = None

    for _ in range(max_pages):
        params: dict[str, Any] = {
            "part": "snippet",
            "videoId": video_id,
            "maxResults": per_page,
            "textFormat": "plainText",
            "order": "time",
            "key": api_key,
        }
        if page_token:
            params["pageToken"] = page_token

        resp = client.get(f"{YOUTUBE_API_BASE}/commentThreads", params=params)

        if resp.status_code == 403:
            body = resp.text.lower()
            if "commentsdisabled" in body:
                # Comments are disabled on this video; skip gracefully.
                return comments
            if "quotaexceeded" in body:
                raise YouTubeAPIError("YouTube API quota exceeded.")
            raise YouTubeAPIError(f"YouTube API forbidden: {resp.text}")

        if resp.status_code != 200:
            raise YouTubeAPIError(
                f"Failed to fetch comments for video {video_id}: HTTP {resp.status_code}"
            )

        data = resp.json()
        for item in data.get("items", []):
            top = item["snippet"]["topLevelComment"]
            snippet = top["snippet"]
            comments.append(
                {
                    "youtube_comment_id": top["id"],
                    "author": snippet.get("authorDisplayName", "Unknown"),
                    "text": snippet.get("textDisplay", ""),
                    "video_id": video_id,
                    "published_at": datetime.fromisoformat(
                        snippet["publishedAt"].replace("Z", "+00:00")
                    ),
                }
            )

        page_token = data.get("nextPageToken")
        if not page_token:
            break

    return comments


def fetch_channel_comments(
    max_videos: int = 5,
    max_pages_per_video: int = 2,
) -> list[dict[str, Any]]:
    """Fetch public top-level comments from the configured YouTube channel."""
    api_key = settings.youtube_api_key
    if not api_key:
        raise YouTubeAPIError("YOUTUBE_API_KEY is not configured.")

    handle = settings.youtube_channel_handle

    with httpx.Client(timeout=15.0) as client:
        playlist_id = _get_uploads_playlist_id(client, handle, api_key)
        video_ids = _get_recent_video_ids(client, playlist_id, api_key, max_videos=max_videos)

        all_comments: list[dict[str, Any]] = []
        for video_id in video_ids:
            all_comments.extend(
                _fetch_video_comments(
                    client,
                    video_id,
                    api_key,
                    max_pages=max_pages_per_video,
                )
            )

    return all_comments
