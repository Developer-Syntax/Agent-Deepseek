#!/usr/bin/env python3
"""
Tool Call Parser - Extract JSON tool calls from DeepSeek text responses
Handles various formats: plain JSON, markdown code blocks, mixed text
"""

import json
import re
import logging
from typing import Dict, Any, Optional, List, Tuple

logger = logging.getLogger(__name__)


class ToolCallParser:
    """Parse tool calls from DeepSeek text-only responses"""
    
    @staticmethod
    def extract_json(text: str) -> Tuple[Optional[Dict[str, Any]], str]:
        """
        Extract JSON from text response
        
        Args:
            text: Raw text from DeepSeek response
            
        Returns:
            Tuple of (parsed_json, error_message)
            If successful: (dict, None)
            If failed: (None, error_message)
        """
        if not text or not text.strip():
            return None, "Empty response"
        
        # Strategy 1: Try to find JSON in code blocks (```json ... ```)
        json_obj, error = ToolCallParser._extract_from_code_block(text)
        if json_obj:
            return json_obj, None
        
        # Strategy 2: Try to find JSON object {...} in text
        json_obj, error = ToolCallParser._extract_json_object(text)
        if json_obj:
            return json_obj, None
        
        # Strategy 3: Try the entire text as JSON
        json_obj, error = ToolCallParser._parse_direct(text.strip())
        if json_obj:
            return json_obj, None
        
        return None, f"No valid JSON found. Tried code blocks, embedded objects, and direct parse. Last error: {error}"
    
    @staticmethod
    def _extract_from_code_block(text: str) -> Tuple[Optional[Dict[str, Any]], str]:
        """Extract JSON from markdown code blocks"""
        # Pattern: ```json\n{...}\n``` or ```\n{...}\n```
        patterns = [
            r'```json\s*\n(.+?)\n```',  # ```json
            r'```\s*\n(\{.+?\})\n```',    # ``` with { }
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.DOTALL | re.MULTILINE)
            if matches:
                for match in matches:
                    json_obj, error = ToolCallParser._parse_direct(match.strip())
                    if json_obj:
                        logger.debug(f"Extracted JSON from code block: {pattern}")
                        return json_obj, None
        
        return None, "No code block with valid JSON found"
    
    @staticmethod
    def _extract_json_object(text: str) -> Tuple[Optional[Dict[str, Any]], str]:
        """Extract JSON object from text (find {...} pattern)"""
        # Find all {...} patterns (handle nested braces)
        stack = []
        start_idx = None
        
        for i, char in enumerate(text):
            if char == '{':
                if not stack:
                    start_idx = i
                stack.append(char)
            elif char == '}':
                if stack:
                    stack.pop()
                    if not stack and start_idx is not None:
                        # Found complete JSON object
                        candidate = text[start_idx:i+1]
                        json_obj, error = ToolCallParser._parse_direct(candidate)
                        if json_obj:
                            logger.debug(f"Extracted JSON object from position {start_idx}:{i+1}")
                            return json_obj, None
                        start_idx = None
        
        return None, "No valid JSON object pattern found"
    
    @staticmethod
    def _parse_direct(text: str) -> Tuple[Optional[Dict[str, Any]], str]:
        """Parse text directly as JSON"""
        try:
            obj = json.loads(text)
            if isinstance(obj, dict):
                return obj, None
            else:
                return None, f"Parsed JSON is not a dict: {type(obj)}"
        except json.JSONDecodeError as e:
            return None, f"JSON decode error: {e}"
        except Exception as e:
            return None, f"Unexpected error: {e}"
    
    @staticmethod
    def validate_tool_call(json_obj: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Validate that JSON has required fields for tool calling
        
        Expected format:
        {
            "action": "call" | "final",
            "tool": "<tool_name>",      # required if action=call
            "input": {...},             # required if action=call
            "output": "..."             # required if action=final
        }
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if "action" not in json_obj:
            return False, "Missing required field: 'action'"
        
        action = json_obj["action"]
        
        if action not in ["call", "final"]:
            return False, f"Invalid action: {action}. Must be 'call' or 'final'"
        
        if action == "call":
            if "tool" not in json_obj:
                return False, "Missing required field: 'tool' (action=call)"
            if "input" not in json_obj:
                return False, "Missing required field: 'input' (action=call)"
            
            if not isinstance(json_obj["tool"], str):
                return False, f"'tool' must be string, got {type(json_obj['tool'])}"
            
            if not isinstance(json_obj["input"], dict):
                return False, f"'input' must be dict, got {type(json_obj['input'])}"
        
        elif action == "final":
            if "output" not in json_obj:
                return False, "Missing required field: 'output' (action=final)"
        
        return True, ""
    
    @staticmethod
    def parse_and_validate(text: str) -> Tuple[Optional[Dict[str, Any]], str]:
        """
        Extract and validate tool call JSON from text
        
        Returns:
            Tuple of (parsed_json, error_message)
        """
        # Extract JSON
        json_obj, error = ToolCallParser.extract_json(text)
        if not json_obj:
            return None, error
        
        # Validate structure
        is_valid, error = ToolCallParser.validate_tool_call(json_obj)
        if not is_valid:
            return None, error
        
        return json_obj, None


# Helper functions
def parse_tool_call(text: str) -> Tuple[Optional[Dict[str, Any]], str]:
    """Convenience function to parse and validate tool call"""
    return ToolCallParser.parse_and_validate(text)


def is_final_answer(json_obj: Dict[str, Any]) -> bool:
    """Check if JSON represents a final answer"""
    return json_obj.get("action") == "final"


def is_tool_call(json_obj: Dict[str, Any]) -> bool:
    """Check if JSON represents a tool call"""
    return json_obj.get("action") == "call"
