import os
import pytest
from unittest.mock import patch, MagicMock
from brain_server import safe_path, ensure_package

def test_ensure_package_already_installed():
    with patch('builtins.__import__') as mock_import:
        with patch('subprocess.run') as mock_run:
            ensure_package("dummy_pkg", "dummy_module")
            mock_import.assert_called_once_with("dummy_module")
            mock_run.assert_not_called()

def test_ensure_package_install_success():
    with patch('builtins.__import__') as mock_import:
        # First import fails, second succeeds
        mock_import.side_effect = [ImportError("No module named dummy_module"), MagicMock()]

        with patch('subprocess.run') as mock_run:
            mock_run.return_value = MagicMock(returncode=0)

            ensure_package("dummy_pkg", "dummy_module")

            assert mock_import.call_count == 2
            mock_run.assert_called_once()

def test_ensure_package_install_failure():
    with patch('builtins.__import__') as mock_import:
        mock_import.side_effect = ImportError("No module")

        with patch('subprocess.run') as mock_run:
            mock_run.return_value = MagicMock(returncode=1, stderr="pip error")

            with pytest.raises(RuntimeError, match="Failed to install dummy_pkg:\npip error"):
                ensure_package("dummy_pkg", "dummy_module")

            mock_run.assert_called_once()

def test_safe_path_valid(tmp_path):
    # Setup a dummy directory and file
    base_dir = tmp_path / "base"
    base_dir.mkdir()
    target_file = base_dir / "target.txt"
    target_file.touch()

    # Get the real paths
    real_base = os.path.realpath(str(base_dir))
    real_target = os.path.realpath(str(target_file))

    # Should return the real path
    assert safe_path(str(target_file), str(base_dir)) == real_target

def test_safe_path_escape_relative(tmp_path):
    base_dir = tmp_path / "base"
    base_dir.mkdir()
    escape_file = tmp_path / "escape.txt"
    escape_file.touch()

    # Path traversal attempt
    relative_escape = os.path.join(str(base_dir), "..", "escape.txt")

    with pytest.raises(ValueError, match=f"Path escape blocked: .*"):
        safe_path(relative_escape, str(base_dir))

def test_safe_path_escape_absolute(tmp_path):
    base_dir = tmp_path / "base"
    base_dir.mkdir()
    escape_file = tmp_path / "escape.txt"
    escape_file.touch()

    # Absolute path outside base directory
    with pytest.raises(ValueError, match=f"Path escape blocked: .*"):
        safe_path(str(escape_file), str(base_dir))
