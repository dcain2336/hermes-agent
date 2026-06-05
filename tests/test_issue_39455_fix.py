"""Regression test for issue #39455: nix-lockfile-fix.yml references wrong files.

The workflow references nix/tui.nix and nix/web.nix in its git-add and
guard-filter, but fix-lockfiles actually modifies nix/lib.nix.
"""
import re
from pathlib import Path


WORKFLOW_PATH = (
    Path(__file__).resolve().parents[1]
    / ".github"
    / "workflows"
    / "nix-lockfile-fix.yml"
)


def test_workflow_references_lib_nix():
    """Ensure the workflow stages nix/lib.nix (not the old tui/web files)."""
    content = WORKFLOW_PATH.read_text()
    assert "git add nix/lib.nix" in content, (
        "Workflow should 'git add nix/lib.nix' but doesn't."
    )
    assert "git add nix/tui.nix" not in content, (
        "Workflow still references old 'nix/tui.nix'."
    )
    assert "git add nix/web.nix" not in content, (
        "Workflow still references old 'nix/web.nix'."
    )


def test_workflow_guard_filter_matches_lib_nix():
    """The guard regex should accept nix/lib.nix as expected."""
    content = WORKFLOW_PATH.read_text()
    m = re.search(r"grep -Ev '(.+?)'", content)
    assert m, "Could not find the guard grep pattern in the workflow."
    pattern = m.group(1)
    assert "lib" in pattern, (
        f"Guard pattern should reference 'lib.nix', got: {pattern}"
    )
    assert "tui" not in pattern, (
        f"Guard pattern still references 'tui.nix': {pattern}"
    )
    assert "web" not in pattern, (
        f"Guard pattern still references 'web.nix': {pattern}"
    )


def test_commit_messages_mention_nix():
    """Both jobs' commit messages should mention nix (already the case)."""
    content = WORKFLOW_PATH.read_text()
    assert "fix(nix):" in content
