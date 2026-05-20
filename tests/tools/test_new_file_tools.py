"""Tests for the new file tools (delete_file, move_file, copy_file, file_diff)."""

import json
from unittest.mock import MagicMock, patch
import pytest

from tools.file_tools import (
    delete_file_tool,
    move_file_tool,
    copy_file_tool,
    file_diff_tool,
)


class TestDeleteFileTool:
    @patch("tools.file_tools._get_file_ops")
    @patch("tools.file_tools._check_sensitive_path")
    def test_delete_file_success(self, mock_check, mock_get):
        mock_check.return_value = None
        mock_ops = MagicMock()
        mock_ops.delete_file.return_value = MagicMock(to_dict=lambda: {"success": True})
        mock_get.return_value = mock_ops

        result = json.loads(delete_file_tool("test.txt"))
        assert result["success"] is True
        mock_ops.delete_file.assert_called_once_with("test.txt")

    @patch("tools.file_tools._check_sensitive_path")
    def test_delete_file_sensitive_path(self, mock_check):
        mock_check.return_value = "Protected path"
        result = json.loads(delete_file_tool("/etc/passwd"))
        assert "error" in result
        assert "Protected path" in result["error"]


class TestMoveFileTool:
    @patch("tools.file_tools._get_file_ops")
    @patch("tools.file_tools._check_sensitive_path")
    def test_move_file_success(self, mock_check, mock_get):
        mock_check.return_value = None
        mock_ops = MagicMock()
        mock_ops.move_file.return_value = MagicMock(to_dict=lambda: {"success": True})
        mock_get.return_value = mock_ops

        result = json.loads(move_file_tool("old.txt", "new.txt"))
        assert result["success"] is True
        mock_ops.move_file.assert_called_once_with("old.txt", "new.txt")

    @patch("tools.file_tools._check_sensitive_path")
    def test_move_file_sensitive_path(self, mock_check):
        mock_check.side_effect = [None, "Protected path"]
        result = json.loads(move_file_tool("safe.txt", "/etc/passwd"))
        assert "error" in result
        assert "Protected path" in result["error"]


class TestCopyFileTool:
    @patch("tools.file_tools._get_file_ops")
    @patch("tools.file_tools._check_sensitive_path")
    def test_copy_file_success(self, mock_check, mock_get):
        mock_check.return_value = None
        mock_ops = MagicMock()
        mock_ops.copy_file.return_value = MagicMock(to_dict=lambda: {"success": True})
        mock_get.return_value = mock_ops

        result = json.loads(copy_file_tool("src.txt", "dst.txt"))
        assert result["success"] is True
        mock_ops.copy_file.assert_called_once_with("src.txt", "dst.txt")

    @patch("tools.file_tools._check_sensitive_path")
    def test_copy_file_sensitive_path(self, mock_check):
        mock_check.return_value = "Protected path"
        result = json.loads(copy_file_tool("/etc/passwd", "copy.txt"))
        assert "error" in result
        assert "Protected path" in result["error"]


class TestFileDiffTool:
    @patch("tools.file_tools._get_file_ops")
    def test_file_diff_success(self, mock_get):
        mock_ops = MagicMock()
        res1 = MagicMock(content="line1\n", error=None)
        res2 = MagicMock(content="line2\n", error=None)
        mock_ops.read_file_raw.side_effect = [res1, res2]
        mock_ops._unified_diff.return_value = "--- a\n+++ b\n-line1\n+line2\n"
        mock_get.return_value = mock_ops

        result = json.loads(file_diff_tool("a.txt", "b.txt"))
        assert result["success"] is True
        assert "diff" in result
        assert "-line1" in result["diff"]

    @patch("tools.file_tools._get_file_ops")
    def test_file_diff_identical(self, mock_get):
        mock_ops = MagicMock()
        res1 = MagicMock(content="line1\n", error=None)
        res2 = MagicMock(content="line1\n", error=None)
        mock_ops.read_file_raw.side_effect = [res1, res2]
        mock_ops._unified_diff.return_value = ""
        mock_get.return_value = mock_ops

        result = json.loads(file_diff_tool("a.txt", "b.txt"))
        assert result["success"] is True
        assert result["diff"] == ""
        assert "identical" in result["message"]

    @patch("tools.file_tools._get_file_ops")
    def test_file_diff_read_error(self, mock_get):
        mock_ops = MagicMock()
        res1 = MagicMock(error="File not found")
        mock_ops.read_file_raw.side_effect = [res1]
        mock_get.return_value = mock_ops

        result = json.loads(file_diff_tool("missing.txt", "b.txt"))
        assert "error" in result
        assert "Error reading missing.txt" in result["error"]
