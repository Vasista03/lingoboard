"""Upload language pack artefacts to GitHub Releases."""

from __future__ import annotations

import argparse
import base64
import json
from pathlib import Path
from typing import Any

import httpx

API_BASE = "https://api.github.com"


def upload_asset(token: str, repo: str, tag: str, asset_path: Path) -> Any:
    """Upload a binary asset to the Release matching the tag."""

    asset_data = asset_path.read_bytes()
    headers = {
        "Authorization": f"token {token}",
        "Content-Type": "application/zip",
    }
    url = f"{API_BASE}/repos/{repo}/releases/tags/{tag}"
    response = httpx.get(url, headers=headers)
    response.raise_for_status()
    upload_url = response.json()["upload_url"].split("{", 1)[0]
    upload_response = httpx.post(
        f"{upload_url}?name={asset_path.name}",
        headers=headers,
        content=asset_data,
    )
    upload_response.raise_for_status()
    return upload_response.json()


def main() -> None:
    """CLI entry for uploading packs.

    Example:
        $ python upload_release.py --token <gh> --repo org/lingotype --tag v0.1.0 --asset dist/hi_pack.zip
    """

    parser = argparse.ArgumentParser(description="LingoType release uploader")
    parser.add_argument("--token", required=True)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--asset", required=True)
    args = parser.parse_args()

    result = upload_asset(args.token, args.repo, args.tag, Path(args.asset))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
