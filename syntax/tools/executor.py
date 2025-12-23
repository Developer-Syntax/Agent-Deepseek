"""Tool execution engine for Deepseek agent"""

import subprocess
import os
import json
import logging
from pathlib import Path
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


class ToolExecutor:
    """Execute tools called by Deepseek agent"""

    def __init__(self):
        self.timeout = 30

    def execute(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a tool with given parameters
        
        Args:
            tool_name: Name of the tool to execute
            parameters: Tool parameters
        
        Returns:
            Dict with success status and result/error
        """
        try:
            if tool_name == "read_file":
                return self._read_file(**parameters)
            elif tool_name == "write_file":
                return self._write_file(**parameters)
            elif tool_name == "execute_shell":
                return self._execute_shell(**parameters)
            elif tool_name == "list_directory":
                return self._list_directory(**parameters)
            elif tool_name == "search_files":
                return self._search_files(**parameters)
            elif tool_name == "copy_file":
                return self._copy_file(**parameters)
            elif tool_name == "delete_file":
                return self._delete_file(**parameters)
            elif tool_name == "git_status":
                return self._git_status(**parameters)
            elif tool_name == "git_commit":
                return self._git_commit(**parameters)
            elif tool_name == "http_request":
                return self._http_request(**parameters)
            elif tool_name == "get_env":
                return self._get_env(**parameters)
            else:
                return {
                    "success": False,
                    "error": f"Unknown tool: {tool_name}"
                }
        except Exception as e:
            logger.error(f"Error executing tool {tool_name}: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    def _read_file(self, file_path: str, max_lines: Optional[int] = None) -> Dict[str, Any]:
        """Read file content"""
        try:
            path = Path(file_path)
            if not path.exists():
                return {"success": False, "error": f"File not found: {file_path}"}
            
            with open(path, 'r') as f:
                lines = f.readlines()
            
            if max_lines:
                lines = lines[:max_lines]
            
            content = ''.join(lines)
            return {
                "success": True,
                "content": content,
                "lines_read": len(lines)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _write_file(self, file_path: str, content: str) -> Dict[str, Any]:
        """Write content to file"""
        try:
            path = Path(file_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(path, 'w') as f:
                f.write(content)
            
            return {
                "success": True,
                "message": f"File written: {file_path}",
                "bytes_written": len(content.encode())
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _execute_shell(self, command: str) -> Dict[str, Any]:
        """Execute shell command"""
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "return_code": result.returncode
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": f"Command timeout after {self.timeout}s"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _list_directory(self, directory_path: str) -> Dict[str, Any]:
        """List directory contents"""
        try:
            path = Path(directory_path)
            if not path.exists():
                return {"success": False, "error": f"Directory not found: {directory_path}"}
            
            items = []
            for item in sorted(path.iterdir()):
                items.append({
                    "name": item.name,
                    "type": "directory" if item.is_dir() else "file",
                    "size": item.stat().st_size if item.is_file() else None
                })
            
            return {
                "success": True,
                "items": items,
                "count": len(items)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _search_files(self, pattern: str, directory: Optional[str] = None) -> Dict[str, Any]:
        """Search for pattern in files"""
        try:
            import re
            search_dir = Path(directory) if directory else Path(".")
            
            if not search_dir.exists():
                return {"success": False, "error": f"Directory not found: {directory}"}
            
            matches = []
            regex = re.compile(pattern)
            
            for filepath in search_dir.rglob("*"):
                if filepath.is_file():
                    try:
                        with open(filepath, 'r', errors='ignore') as f:
                            for i, line in enumerate(f, 1):
                                if regex.search(line):
                                    matches.append({
                                        "file": str(filepath),
                                        "line": i,
                                        "content": line.strip()
                                    })
                    except:
                        pass
            
            return {
                "success": True,
                "matches": matches[:100],
                "total_matches": len(matches)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _copy_file(self, source: str, destination: str) -> Dict[str, Any]:
        """Copy file or directory"""
        try:
            import shutil
            src = Path(source)
            dst = Path(destination)
            
            if not src.exists():
                return {"success": False, "error": f"Source not found: {source}"}
            
            dst.parent.mkdir(parents=True, exist_ok=True)
            
            if src.is_dir():
                shutil.copytree(src, dst, dirs_exist_ok=True)
            else:
                shutil.copy2(src, dst)
            
            return {
                "success": True,
                "message": f"Copied {source} to {destination}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _delete_file(self, file_path: str) -> Dict[str, Any]:
        """Delete file or directory"""
        try:
            import shutil
            path = Path(file_path)
            
            if not path.exists():
                return {"success": False, "error": f"Path not found: {file_path}"}
            
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()
            
            return {
                "success": True,
                "message": f"Deleted: {file_path}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _git_status(self, repo_path: Optional[str] = None) -> Dict[str, Any]:
        """Get git status"""
        try:
            path = repo_path or "."
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=path,
                capture_output=True,
                text=True
            )
            
            return {
                "success": result.returncode == 0,
                "status": result.stdout,
                "error": result.stderr if result.returncode != 0 else None
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _git_commit(self, message: str, repo_path: Optional[str] = None) -> Dict[str, Any]:
        """Commit changes to git"""
        try:
            path = repo_path or "."
            subprocess.run(["git", "add", "."], cwd=path, check=True)
            result = subprocess.run(
                ["git", "commit", "-m", message],
                cwd=path,
                capture_output=True,
                text=True
            )
            
            return {
                "success": result.returncode == 0,
                "message": result.stdout,
                "error": result.stderr if result.returncode != 0 else None
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _http_request(self, url: str, method: str, data: Optional[Dict] = None, 
                     headers: Optional[Dict] = None) -> Dict[str, Any]:
        """Make HTTP request"""
        try:
            import requests
            
            request_kwargs = {
                "headers": headers or {},
                "timeout": self.timeout
            }
            
            if data:
                request_kwargs["json"] = data
            
            if method == "GET":
                response = requests.get(url, **request_kwargs)
            elif method == "POST":
                response = requests.post(url, **request_kwargs)
            elif method == "PUT":
                response = requests.put(url, **request_kwargs)
            elif method == "DELETE":
                response = requests.delete(url, **request_kwargs)
            else:
                return {"success": False, "error": f"Unknown method: {method}"}
            
            try:
                response_data = response.json()
            except:
                response_data = response.text
            
            return {
                "success": response.status_code < 400,
                "status_code": response.status_code,
                "data": response_data
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _get_env(self, var_name: str) -> Dict[str, Any]:
        """Get environment variable"""
        try:
            value = os.getenv(var_name)
            if value is None:
                return {
                    "success": False,
                    "error": f"Environment variable not found: {var_name}"
                }
            
            return {
                "success": True,
                "value": value
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
