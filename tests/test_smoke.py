"""Smoke tests — verify the project structure and basic sanity before any real code exists."""
import os


def test_env_example_exists():
    root = os.path.dirname(os.path.dirname(__file__))
    assert os.path.exists(os.path.join(root, ".env.example"))


def test_gitignore_blocks_env():
    root = os.path.dirname(os.path.dirname(__file__))
    gitignore = os.path.join(root, ".gitignore")
    assert os.path.exists(gitignore)
    content = open(gitignore).read()
    assert ".env" in content


def test_requirements_file_exists():
    root = os.path.dirname(os.path.dirname(__file__))
    assert os.path.exists(os.path.join(root, "requirements.txt"))


def test_placeholder():
    """Always-passing placeholder — replace with real tests as phases are built."""
    assert 1 + 1 == 2
