"""GitHub API client for code review.

Provides access to GitHub pull requests, repositories, and diffs
for the code review system.
"""

from __future__ import annotations

import os
import re
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    pass


class GitHubError(Exception):
    """Error in GitHub operations."""


class GitHubClient:
    """Client for GitHub API operations."""

    # Pattern for GitHub PR URLs
    PR_URL_PATTERN = re.compile(r"https?://github\.com/([^/]+)/([^/]+)/pull/(\d+)")

    # Pattern for GitHub repo URLs
    REPO_URL_PATTERN = re.compile(
        r"https?://github\.com/([^/]+)/([^/]+?)(?:\.git)?(?:/.*)?$"
    )

    def __init__(self, token: str | None = None) -> None:
        """Initialize the GitHub client.

        Args:
            token: GitHub personal access token. Falls back to GITHUB_TOKEN env var.
        """
        self._token = token or os.environ.get("GITHUB_TOKEN")
        self._api_base = "https://api.github.com"

    @property
    def token(self) -> str | None:
        """Get the GitHub token."""
        return self._token

    @property
    def is_authenticated(self) -> bool:
        """Check if we have authentication."""
        return self._token is not None

    def _make_request(
        self,
        method: str,
        endpoint: str,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Make an API request to GitHub.

        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint (e.g., /repos/owner/repo/pulls/123)
            **kwargs: Additional arguments to pass to httpx

        Returns:
            JSON response as a dictionary.

        Raises:
            GitHubError: If the request fails.
        """
        import httpx

        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }

        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"

        url = f"{self._api_base}{endpoint}"

        try:
            with httpx.Client(timeout=30.0) as client:
                response = client.request(method, url, headers=headers, **kwargs)

                if response.status_code == 401:
                    raise GitHubError(
                        "GitHub authentication failed. Check your GITHUB_TOKEN."
                    )
                elif response.status_code == 403:
                    raise GitHubError(
                        "GitHub rate limit exceeded or insufficient permissions."
                    )
                elif response.status_code == 404:
                    raise GitHubError(f"GitHub resource not found: {endpoint}")
                elif response.status_code >= 400:
                    raise GitHubError(
                        f"GitHub API error ({response.status_code}): {response.text}"
                    )

                return response.json()  # type: ignore[no-any-return]
        except httpx.RequestError as e:
            raise GitHubError(f"Failed to connect to GitHub: {e}") from e

    def parse_pr_url(self, url: str) -> tuple[str, str, int] | None:
        """Parse a GitHub PR URL into components.

        Args:
            url: GitHub PR URL.

        Returns:
            Tuple of (owner, repo, pr_number) or None if not a valid PR URL.
        """
        match = self.PR_URL_PATTERN.match(url)
        if match:
            return match.group(1), match.group(2), int(match.group(3))
        return None

    def parse_repo_url(self, url: str) -> tuple[str, str] | None:
        """Parse a GitHub repo URL into components.

        Args:
            url: GitHub repo URL.

        Returns:
            Tuple of (owner, repo) or None if not a valid repo URL.
        """
        match = self.REPO_URL_PATTERN.match(url)
        if match:
            return match.group(1), match.group(2)
        return None

    def get_pull_request(self, owner: str, repo: str, pr_number: int) -> dict[str, Any]:
        """Get pull request details.

        Args:
            owner: Repository owner.
            repo: Repository name.
            pr_number: Pull request number.

        Returns:
            Pull request data.

        Raises:
            GitHubError: If the request fails.
        """
        return self._make_request("GET", f"/repos/{owner}/{repo}/pulls/{pr_number}")

    def get_pr_diff(self, owner: str, repo: str, pr_number: int) -> str:
        """Get the diff for a pull request.

        Args:
            owner: Repository owner.
            repo: Repository name.
            pr_number: Pull request number.

        Returns:
            Diff content as a string.

        Raises:
            GitHubError: If the request fails.
        """
        import httpx

        headers = {
            "Accept": "application/vnd.github.diff",
            "X-GitHub-Api-Version": "2022-11-28",
        }

        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"

        url = f"{self._api_base}/repos/{owner}/{repo}/pulls/{pr_number}"

        try:
            with httpx.Client(timeout=60.0) as client:
                response = client.get(url, headers=headers)

                if response.status_code >= 400:
                    raise GitHubError(
                        f"Failed to get PR diff ({response.status_code}): {response.text}"
                    )

                return response.text
        except httpx.RequestError as e:
            raise GitHubError(f"Failed to connect to GitHub: {e}") from e

    def get_pr_files(
        self, owner: str, repo: str, pr_number: int
    ) -> list[dict[str, Any]]:
        """Get the list of files changed in a pull request.

        Args:
            owner: Repository owner.
            repo: Repository name.
            pr_number: Pull request number.

        Returns:
            List of file change data.

        Raises:
            GitHubError: If the request fails.
        """
        return self._make_request(  # type: ignore[return-value]
            "GET", f"/repos/{owner}/{repo}/pulls/{pr_number}/files"
        )

    def clone_repo(
        self,
        owner: str,
        repo: str,
        target_path: Path | None = None,
        ref: str | None = None,
    ) -> Path:
        """Clone a GitHub repository.

        Args:
            owner: Repository owner.
            repo: Repository name.
            target_path: Where to clone. Uses temp directory if not specified.
            ref: Git ref to checkout after cloning.

        Returns:
            Path to the cloned repository.

        Raises:
            GitHubError: If cloning fails.
        """
        from git import Repo

        if target_path is None:
            target_path = Path(tempfile.mkdtemp(prefix=f"review_{owner}_{repo}_"))

        # Build clone URL with token if available
        if self._token:
            clone_url = f"https://{self._token}@github.com/{owner}/{repo}.git"
        else:
            clone_url = f"https://github.com/{owner}/{repo}.git"

        try:
            git_repo = Repo.clone_from(clone_url, target_path)

            if ref:
                git_repo.git.checkout(ref)

            return target_path
        except Exception as e:
            raise GitHubError(f"Failed to clone {owner}/{repo}: {e}") from e


def create_github_client(token: str | None = None) -> GitHubClient:
    """Create a GitHub client.

    Args:
        token: Optional GitHub token. Uses GITHUB_TOKEN env var if not provided.

    Returns:
        Configured GitHub client.
    """
    return GitHubClient(token=token)
