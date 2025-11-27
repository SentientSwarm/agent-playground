"""Git adapter for code review system.

Handles resolving input references (PR URLs, branches, commits) and
extracting diffs for review.
"""

from __future__ import annotations

import re
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from agent_playground.code_review.models import DiffHunk, FileDiff, ReviewInput

if TYPE_CHECKING:
    from git import Repo

    from agent_playground.code_review.github import GitHubClient


class GitAdapterError(Exception):
    """Error in git operations."""


class GitAdapter:
    """Adapter for Git operations needed by code review."""

    # Pattern for GitHub/GitLab PR URLs
    PR_URL_PATTERN = re.compile(
        r"https?://(?:github\.com|gitlab\.com)/([^/]+)/([^/]+)/(?:pull|merge_requests)/(\d+)"
    )

    # Pattern for GitHub repo URLs
    GITHUB_REPO_PATTERN = re.compile(
        r"https?://github\.com/([^/]+)/([^/]+?)(?:\.git)?(?:/.*)?$"
    )

    # Pattern for commit hash (7-40 hex characters)
    COMMIT_HASH_PATTERN = re.compile(r"^[0-9a-f]{7,40}$", re.IGNORECASE)

    # Pattern for commit range
    COMMIT_RANGE_PATTERN = re.compile(
        r"^([0-9a-f]{7,40})\.\.([0-9a-f]{7,40})$", re.IGNORECASE
    )

    def __init__(
        self,
        repo_path: str | Path | None = None,
        github_token: str | None = None,
    ) -> None:
        """Initialize the git adapter.

        Args:
            repo_path: Path to the git repository, or GitHub URL.
                       Uses current directory if not specified.
            github_token: GitHub personal access token for API access.
        """
        self._github_token = github_token
        self._github_client: GitHubClient | None = None
        self._cloned_repo_path: Path | None = None

        # Check if repo_path is a GitHub URL
        if repo_path and isinstance(repo_path, str):
            github_match = self.GITHUB_REPO_PATTERN.match(repo_path)
            if github_match:
                # Clone the repo
                owner, repo_name = github_match.group(1), github_match.group(2)
                self._repo_path = self._clone_github_repo(owner, repo_name)
                self._cloned_repo_path = self._repo_path
            else:
                self._repo_path = Path(repo_path)
        elif repo_path:
            self._repo_path = Path(repo_path)
        else:
            self._repo_path = Path.cwd()

        self._repo: Repo | None = None

    @property
    def github_client(self) -> GitHubClient:
        """Get the GitHub client (lazy initialization)."""
        if self._github_client is None:
            from agent_playground.code_review.github import GitHubClient

            self._github_client = GitHubClient(token=self._github_token)
        return self._github_client

    def _clone_github_repo(self, owner: str, repo_name: str) -> Path:
        """Clone a GitHub repository to a temp directory.

        Args:
            owner: Repository owner.
            repo_name: Repository name.

        Returns:
            Path to the cloned repository.
        """
        target_path = Path(tempfile.mkdtemp(prefix=f"review_{owner}_{repo_name}_"))
        return self.github_client.clone_repo(owner, repo_name, target_path)

    @property
    def repo(self) -> Repo:
        """Get the git repository instance (lazy initialization)."""
        if self._repo is None:
            try:
                from git import Repo

                self._repo = Repo(self._repo_path, search_parent_directories=True)
            except Exception as e:
                raise GitAdapterError(
                    f"Failed to open git repository at {self._repo_path}: {e}"
                ) from e
        return self._repo

    def resolve_input(self, input_ref: str) -> tuple[str, str, str | None, str | None]:
        """Resolve input reference to a ref and base with human-readable names.

        Args:
            input_ref: PR URL, branch name, or commit hash.

        Returns:
            Tuple of (ref, base, ref_name, base_name) where:
            - ref: commit hash to review
            - base: base commit hash for comparison
            - ref_name: human-readable name (branch, PR number, or short hash)
            - base_name: base branch name (e.g., 'main')

        Raises:
            GitAdapterError: If the input cannot be resolved.
        """
        # Check for PR URL
        pr_match = self.PR_URL_PATTERN.match(input_ref)
        if pr_match:
            return self._resolve_pr_url(input_ref, pr_match)

        # Check for commit range
        range_match = self.COMMIT_RANGE_PATTERN.match(input_ref)
        if range_match:
            ref_sha = range_match.group(2)
            base_sha = range_match.group(1)
            return ref_sha, base_sha, ref_sha[:7], base_sha[:7]

        # Check for commit hash
        if self.COMMIT_HASH_PATTERN.match(input_ref):
            return self._resolve_commit(input_ref)

        # Assume it's a branch name
        return self._resolve_branch(input_ref)

    def _resolve_pr_url(
        self, url: str, match: re.Match[str]
    ) -> tuple[str, str, str | None, str | None]:
        """Resolve a PR URL to ref and base.

        Uses the GitHub API to get PR head and base refs.
        """
        owner = match.group(1)
        repo_name = match.group(2)
        pr_number = int(match.group(3))

        # Check if this is a GitLab URL (not yet supported)
        if "gitlab.com" in url:
            raise GitAdapterError(
                f"GitLab PR resolution not yet supported. "
                f"Please use a branch name or commit hash instead. "
                f"Detected MR !{pr_number} in {owner}/{repo_name}"
            )

        try:
            pr_data = self.github_client.get_pull_request(owner, repo_name, pr_number)

            head_sha = pr_data["head"]["sha"]
            base_sha = pr_data["base"]["sha"]
            head_ref = pr_data["head"]["ref"]  # Branch name like "feature-branch"
            base_ref = pr_data["base"]["ref"]  # Branch name like "main"

            # If we don't have a local repo or it's a different repo, clone it
            if self._cloned_repo_path is None:
                self._repo_path = self._clone_github_repo(owner, repo_name)
                self._cloned_repo_path = self._repo_path
                self._repo = None  # Reset cached repo

                # Fetch the PR head ref
                from git import Repo

                git_repo = Repo(self._repo_path)
                git_repo.remotes.origin.fetch(f"pull/{pr_number}/head:pr-{pr_number}")

            # Use PR number as ref name for clarity
            ref_name = f"PR #{pr_number} ({head_ref})"
            return head_sha, base_sha, ref_name, base_ref

        except Exception as e:
            if "GitHubError" in type(e).__name__:
                raise GitAdapterError(f"GitHub API error: {e}") from e
            raise GitAdapterError(f"Failed to resolve PR #{pr_number}: {e}") from e

    def _resolve_commit(
        self, commit_hash: str
    ) -> tuple[str, str, str | None, str | None]:
        """Resolve a commit hash to ref and base (parent commit)."""
        try:
            commit = self.repo.commit(commit_hash)
            ref_name = commit_hash[:7]  # Short hash as name

            if commit.parents:
                parent_sha = str(commit.parents[0].hexsha)
                # Try to find which branch the parent is on
                base_name = self._find_branch_for_commit(parent_sha)
                return str(commit.hexsha), parent_sha, ref_name, base_name

            # First commit in repo, compare against empty tree
            return (
                str(commit.hexsha),
                "4b825dc642cb6eb9a060e54bf8d69288fbee4904",
                ref_name,
                "(empty tree)",
            )
        except Exception as e:
            raise GitAdapterError(f"Failed to resolve commit {commit_hash}: {e}") from e

    def _find_branch_for_commit(self, commit_sha: str) -> str | None:
        """Find which branch a commit belongs to.

        Args:
            commit_sha: The commit SHA to look up.

        Returns:
            Branch name if found, or short SHA if not on a branch.
        """
        try:
            # Check if commit is at the tip of any branch
            for branch in self.repo.heads:
                if str(branch.commit.hexsha) == commit_sha:
                    return branch.name

            # Check if it's on the default branch's history
            default_branch = self._get_default_branch()
            default_name = default_branch.name  # type: ignore[attr-defined]

            # See if the commit is an ancestor of the default branch
            try:
                if self.repo.is_ancestor(commit_sha, default_branch.commit):  # type: ignore[attr-defined]
                    return default_name
            except Exception:
                pass

            # Fall back to short SHA
            return commit_sha[:7]
        except Exception:
            return commit_sha[:7]

    def _resolve_branch(
        self, branch_name: str
    ) -> tuple[str, str, str | None, str | None]:
        """Resolve a branch name to ref and merge base."""
        try:
            # Get the branch
            if branch_name in self.repo.heads:
                branch = self.repo.heads[branch_name]
            elif branch_name in [ref.name for ref in self.repo.refs]:  # type: ignore[attr-defined]
                branch = self.repo.refs[branch_name]  # type: ignore[index]
            else:
                raise GitAdapterError(f"Branch '{branch_name}' not found")

            # Find merge base with default branch
            default_branch = self._get_default_branch()
            default_name = default_branch.name  # type: ignore[attr-defined]
            merge_base = self.repo.merge_base(
                branch.commit, default_branch.commit  # type: ignore[attr-defined]
            )

            if not merge_base:
                raise GitAdapterError(
                    f"No merge base found between {branch_name} and {default_name}"
                )

            return (
                str(branch.commit.hexsha),
                str(merge_base[0].hexsha),  # type: ignore[union-attr]
                branch_name,
                default_name,
            )
        except GitAdapterError:
            raise
        except Exception as e:
            raise GitAdapterError(f"Failed to resolve branch {branch_name}: {e}") from e

    def _get_default_branch(self) -> object:
        """Get the default branch (main or master)."""
        for name in ["main", "master"]:
            if name in self.repo.heads:
                return self.repo.heads[name]

        # Fall back to the first branch if neither main nor master exists
        if self.repo.heads:
            return self.repo.heads[0]

        raise GitAdapterError("No default branch found (tried main, master)")

    def find_merge_base(self, ref1: str, ref2: str) -> str:
        """Find the merge base between two refs.

        Args:
            ref1: First reference (commit/branch).
            ref2: Second reference (commit/branch).

        Returns:
            The merge base commit hash.

        Raises:
            GitAdapterError: If merge base cannot be found.
        """
        try:
            commit1 = self.repo.commit(ref1)
            commit2 = self.repo.commit(ref2)
            merge_base = self.repo.merge_base(commit1, commit2)

            if not merge_base:
                raise GitAdapterError(f"No merge base found between {ref1} and {ref2}")

            return str(merge_base[0].hexsha)  # type: ignore[union-attr]
        except GitAdapterError:
            raise
        except Exception as e:
            raise GitAdapterError(f"Failed to find merge base: {e}") from e

    def get_diff(self, ref: str, base: str) -> list[FileDiff]:
        """Get the diff between ref and base.

        Args:
            ref: The reference to compare (newer commits).
            base: The base reference (older commits).

        Returns:
            List of FileDiff objects representing changed files.

        Raises:
            GitAdapterError: If diff cannot be generated.
        """
        try:
            base_commit = self.repo.commit(base)
            ref_commit = self.repo.commit(ref)

            diffs = base_commit.diff(ref_commit, create_patch=True)
            file_diffs: list[FileDiff] = []

            for diff in diffs:
                file_diff = self._process_diff_item(diff)
                if file_diff:
                    file_diffs.append(file_diff)

            return file_diffs
        except Exception as e:
            raise GitAdapterError(
                f"Failed to get diff between {base} and {ref}: {e}"
            ) from e

    def _process_diff_item(self, diff: object) -> FileDiff | None:
        """Process a single diff item into a FileDiff."""
        # Get file path
        if diff.b_path:  # type: ignore[attr-defined]
            path = diff.b_path  # type: ignore[attr-defined]
        elif diff.a_path:  # type: ignore[attr-defined]
            path = diff.a_path  # type: ignore[attr-defined]
        else:
            return None

        # Determine file status
        is_new = diff.new_file  # type: ignore[attr-defined]
        is_deleted = diff.deleted_file  # type: ignore[attr-defined]
        is_renamed = diff.renamed  # type: ignore[attr-defined]
        old_path = diff.a_path if is_renamed else None  # type: ignore[attr-defined]

        # Get diff content
        try:
            diff_content = diff.diff.decode("utf-8") if diff.diff else ""  # type: ignore[attr-defined]
        except UnicodeDecodeError:
            diff_content = "[Binary file]"

        # Parse hunks from diff content
        hunks = self._parse_hunks(
            path, diff_content, is_new, is_deleted, is_renamed, old_path
        )

        # Count additions and deletions
        additions = 0
        deletions = 0
        for line in diff_content.split("\n"):
            if line.startswith("+") and not line.startswith("+++"):
                additions += 1
            elif line.startswith("-") and not line.startswith("---"):
                deletions += 1

        # Get full file content for new/modified files
        content = None
        if not is_deleted:
            try:
                content = self._get_file_content(path)
            except Exception:
                pass  # Content not available

        return FileDiff(
            path=path,
            hunks=hunks,
            additions=additions,
            deletions=deletions,
            is_new=is_new,
            is_deleted=is_deleted,
            is_renamed=is_renamed,
            old_path=old_path,
            content=content,
        )

    def _parse_hunks(
        self,
        file_path: str,
        diff_content: str,
        is_new: bool,
        is_deleted: bool,
        is_renamed: bool,
        old_path: str | None,
    ) -> list[DiffHunk]:
        """Parse diff content into hunks."""
        hunks: list[DiffHunk] = []
        hunk_pattern = re.compile(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")

        current_hunk_content: list[str] = []
        current_hunk_match: re.Match[str] | None = None

        for line in diff_content.split("\n"):
            match = hunk_pattern.match(line)
            if match:
                # Save previous hunk if exists
                if current_hunk_match:
                    hunks.append(
                        self._create_hunk(
                            file_path,
                            current_hunk_match,
                            "\n".join(current_hunk_content),
                            is_new,
                            is_deleted,
                            is_renamed,
                            old_path,
                        )
                    )

                current_hunk_match = match
                current_hunk_content = [line]
            elif current_hunk_match:
                current_hunk_content.append(line)

        # Save last hunk
        if current_hunk_match:
            hunks.append(
                self._create_hunk(
                    file_path,
                    current_hunk_match,
                    "\n".join(current_hunk_content),
                    is_new,
                    is_deleted,
                    is_renamed,
                    old_path,
                )
            )

        return hunks

    def _create_hunk(
        self,
        file_path: str,
        match: re.Match[str],
        content: str,
        is_new: bool,
        is_deleted: bool,
        is_renamed: bool,
        old_path: str | None,
    ) -> DiffHunk:
        """Create a DiffHunk from parsed data."""
        return DiffHunk(
            file_path=file_path,
            old_start=int(match.group(1)),
            old_count=int(match.group(2) or 1),
            new_start=int(match.group(3)),
            new_count=int(match.group(4) or 1),
            content=content,
            is_new_file=is_new,
            is_deleted=is_deleted,
            is_renamed=is_renamed,
            old_path=old_path,
        )

    def _get_file_content(self, file_path: str) -> str:
        """Get the content of a file at HEAD."""
        try:
            blob = self.repo.head.commit.tree / file_path
            return blob.data_stream.read().decode("utf-8")  # type: ignore[no-any-return]
        except Exception:
            # Try reading from working directory
            full_path = self._repo_path / file_path
            if full_path.exists():
                return full_path.read_text()
            raise

    def prepare_review_input(
        self, input_ref: str, base_ref: str | None = None
    ) -> ReviewInput:
        """Prepare complete review input from a reference.

        Args:
            input_ref: PR URL, branch name, or commit hash.
            base_ref: Optional explicit base reference.

        Returns:
            ReviewInput ready for the review agents.

        Raises:
            GitAdapterError: If input cannot be prepared.
        """
        # Resolve the input
        ref, auto_base, ref_name, auto_base_name = self.resolve_input(input_ref)
        base = base_ref if base_ref else auto_base
        base_name = auto_base_name if not base_ref else base_ref

        # Get the diff
        files = self.get_diff(ref, base)

        return ReviewInput(
            ref=ref,
            base=base,
            ref_name=ref_name,
            base_name=base_name,
            files=files,
            repository_path=str(self._repo_path),
        )
