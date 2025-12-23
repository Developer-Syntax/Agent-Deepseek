#!/usr/bin/env python3
"""
Agent Orchestrator for DeepSeek Tool Calling (FIXED VERSION)
Improvements:
- Stronger system prompt with more examples
- Better JSON extraction (handles more edge cases)
- More detailed logging for debugging
- Fallback strategies when DeepSeek doesn't follow instructions
"""

import json
import logging
import re
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field

# Import dependencies
try:
    from syntax.ai.deepseek import Deepseek
    from syntax.ai.response_parser import ResponseParser
    from syntax.ai.tool_call_parser import ToolCallParser
    from syntax.tools.executor import ToolExecutor
    from syntax.tools.definitions import get_all_tools
except ImportError as e:
    print(f"Warning: Import error: {e}")
    print("Make sure all required modules are in the correct paths")

logger = logging.getLogger(__name__)


@dataclass
class AgentConfig:
    """Configuration for agent behavior"""
    max_iterations: int = 10
    max_retry_on_json_error: int = 3
    max_retry_on_tool_error: int = 2
    verbose: bool = True
    debug: bool = False  # NEW: Extra debug logging
    system_prompt_override: Optional[str] = None


@dataclass
class AgentIteration:
    """Single iteration in the agent loop"""
    iteration: int
    action: str  # "call" or "final"
    tool_name: Optional[str] = None
    tool_input: Optional[Dict] = None
    tool_result: Optional[Dict] = None
    response_text: str = ""
    error: Optional[str] = None


class AgentWithTools:
    """
    Orchestrator for DeepSeek Agent with Tool Calling (FIXED VERSION)
    """
    
    # IMPROVED SYSTEM PROMPT with more examples and stricter instructions
    SYSTEM_PROMPT = """You are an AI assistant with access to tools. 

⚠️ CRITICAL INSTRUCTIONS ⚠️
1. You MUST respond with ONLY valid JSON
2. NO text before or after the JSON
3. NO explanations or comments
4. ONLY the JSON object

**Response Format:**

To use a tool:
{"action": "call", "tool": "tool_name", "input": {"param": "value"}}

To give final answer:
{"action": "final", "output": "your complete answer here"}

**Available Tools:**
%TOOLS%

**Examples:**

User: "List files in /home"
You: {"action": "call", "tool": "list_directory", "input": {"directory_path": "/home"}}

System: "Tool result: {success: true, count: 5, items: [...]}"
You: {"action": "final", "output": "There are 5 files in /home directory."}

User: "Read config.py and count lines"
You: {"action": "call", "tool": "read_file", "input": {"file_path": "config.py"}}

System: "Tool result: {success: true, content: '...', lines_read: 42}"
You: {"action": "final", "output": "The file config.py has 42 lines."}

**REMEMBER:**
- Output ONLY JSON (no other text!)
- Use "action": "call" to call a tool
- Use "action": "final" for your final answer
- Make sure JSON is valid and parseable

Now respond to the user's request:"""

    def __init__(self, 
                 deepseek_client: Deepseek,
                 tool_executor: Optional[ToolExecutor] = None,
                 config: Optional[AgentConfig] = None):
        """Initialize agent"""
        self.deepseek = deepseek_client
        self.executor = tool_executor or ToolExecutor()
        self.config = config or AgentConfig()
        self.available_tools = get_all_tools()
        
        # Build system prompt with tools
        self.system_prompt = self._build_system_prompt()
        
        # Session management
        self.session_id = None
        self.conversation_history: List[AgentIteration] = []
    
    def _build_system_prompt(self) -> str:
        """Build system prompt with tool definitions"""
        if self.config.system_prompt_override:
            return self.config.system_prompt_override
        
        # Format tools for the prompt
        tools_text = "\n".join([
            f"- {tool['function']['name']}: {tool['function']['description']}"
            for tool in self.available_tools
        ])
        
        return self.SYSTEM_PROMPT.replace("%TOOLS%", tools_text)
    
    def run_agentic_loop(self, 
                        user_prompt: str,
                        max_iterations: Optional[int] = None) -> Dict[str, Any]:
        """Main agent loop"""
        max_iter = max_iterations or self.config.max_iterations
        self.conversation_history = []
        
        # Initialize session
        if not self.session_id:
            session_result = self.deepseek.create_session()
            if not session_result.get("success"):
                return {
                    "success": False,
                    "error": f"Failed to create session: {session_result.get('error')}",
                    "iterations": []
                }
            self.session_id = session_result.get("data", {}).get("session_id")
        
        # Start with system prompt + user prompt
        current_message = f"{self.system_prompt}\n\nUser: {user_prompt}"
        
        for iteration in range(1, max_iter + 1):
            if self.config.verbose:
                print(f"\n{'='*70}")
                print(f"ITERATION {iteration}/{max_iter}")
                print(f"{'='*70}")
            
            # Send message to DeepSeek
            response = self._send_message(current_message)
            
            if not response.get("success"):
                error_msg = f"DeepSeek API error: {response.get('error')}"
                self.conversation_history.append(AgentIteration(
                    iteration=iteration,
                    action="error",
                    response_text="",
                    error=error_msg
                ))
                return {
                    "success": False,
                    "error": error_msg,
                    "iterations": self.conversation_history
                }
            
            # Parse response text
            response_text = self._extract_text(response)
            
            if self.config.verbose:
                print(f"\nDeepSeek Response (first 300 chars):")
                print(response_text[:300] + "..." if len(response_text) > 300 else response_text)
            
            if self.config.debug:
                print(f"\n[DEBUG] Full response text:")
                print(response_text)
            
            # Parse tool call from text (with improved extraction)
            parsed_result = self._parse_with_retry(response_text, iteration)
            
            if not parsed_result["success"]:
                # Failed to parse after retries
                self.conversation_history.append(AgentIteration(
                    iteration=iteration,
                    action="error",
                    response_text=response_text,
                    error=parsed_result["error"]
                ))
                return {
                    "success": False,
                    "error": f"Failed to parse response: {parsed_result['error']}\n\nResponse was: {response_text[:200]}",
                    "iterations": self.conversation_history
                }
            
            json_obj = parsed_result["json"]
            action = json_obj["action"]
            
            # Handle final answer
            if action == "final":
                final_output = json_obj.get("output", "")
                self.conversation_history.append(AgentIteration(
                    iteration=iteration,
                    action="final",
                    response_text=response_text
                ))
                
                if self.config.verbose:
                    print(f"\n✅ FINAL ANSWER:\n{final_output}")
                
                return {
                    "success": True,
                    "final_output": final_output,
                    "iterations": self.conversation_history
                }
            
            # Handle tool call
            elif action == "call":
                tool_name = json_obj["tool"]
                tool_input = json_obj["input"]
                
                if self.config.verbose:
                    print(f"\n🔧 Calling tool: {tool_name}")
                    print(f"   Input: {json.dumps(tool_input, indent=2)}")
                
                # Execute tool
                tool_result = self._execute_tool_with_retry(tool_name, tool_input)
                
                self.conversation_history.append(AgentIteration(
                    iteration=iteration,
                    action="call",
                    tool_name=tool_name,
                    tool_input=tool_input,
                    tool_result=tool_result,
                    response_text=response_text
                ))
                
                if self.config.verbose:
                    result_preview = json.dumps(tool_result, indent=2)[:200]
                    print(f"   Result: {result_preview}...")
                
                # Prepare next message with tool result
                current_message = self._format_tool_result_message(
                    tool_name, tool_input, tool_result
                )
        
        # Max iterations reached
        return {
            "success": False,
            "error": f"Max iterations ({max_iter}) reached without final answer",
            "iterations": self.conversation_history,
            "last_response": response_text if 'response_text' in locals() else None
        }
    
    def _send_message(self, message: str) -> Dict[str, Any]:
        """Send message to DeepSeek"""
        try:
            return self.deepseek.send_message(
                prompt=message,
                use_last_message_as_parent=True
            )
        except Exception as e:
            logger.error(f"Error sending message: {e}")
            return {"success": False, "error": str(e)}
    
    def _extract_text(self, response: Dict[str, Any]) -> str:
        """Extract text from DeepSeek response"""
        try:
            parser = ResponseParser(response.get("data", {}))
            return parser.get_text()
        except Exception as e:
            logger.error(f"Error parsing response: {e}")
            return ""
    
    def _parse_with_retry(self, text: str, iteration: int) -> Dict[str, Any]:
        """Parse JSON from text with retry on error and IMPROVED extraction"""
        max_retry = self.config.max_retry_on_json_error
        
        for attempt in range(1, max_retry + 1):
            # Try parsing
            json_obj, error = ToolCallParser.parse_and_validate(text)
            
            if json_obj:
                if self.config.debug:
                    print(f"[DEBUG] Successfully parsed JSON: {json_obj}")
                return {"success": True, "json": json_obj}
            
            # If parsing failed, try fallback strategies
            if attempt == 1:
                # FALLBACK 1: Try to find ANY JSON-like structure
                json_obj = self._fallback_json_extraction(text)
                if json_obj:
                    if self.config.debug:
                        print(f"[DEBUG] Fallback extraction succeeded: {json_obj}")
                    return {"success": True, "json": json_obj}
            
            if attempt < max_retry:
                # Retry: Send correction message to DeepSeek
                if self.config.verbose:
                    print(f"\n⚠️  JSON parse error (attempt {attempt}/{max_retry})")
                    print(f"   Error: {error}")
                    print(f"   Asking DeepSeek to correct...")
                
                correction_msg = f"""ERROR: Your previous response was not valid JSON.

Error: {error}

Your response was: {text[:200]}

Please respond again with ONLY valid JSON. No additional text.

REQUIRED FORMAT (choose one):

To call a tool:
{{"action": "call", "tool": "tool_name", "input": {{"param": "value"}}}}

To give final answer:
{{"action": "final", "output": "your answer"}}

Respond with ONLY the JSON object (nothing else):"""
                
                response = self._send_message(correction_msg)
                if response.get("success"):
                    text = self._extract_text(response)
                    if self.config.debug:
                        print(f"[DEBUG] Retry response: {text}")
                else:
                    break
        
        return {"success": False, "error": error}
    
    def _fallback_json_extraction(self, text: str) -> Optional[Dict[str, Any]]:
        """
        FALLBACK: More aggressive JSON extraction
        Tries to find JSON even if DeepSeek added extra text
        """
        try:
            # Strategy 1: Look for "action" keyword and extract from there
            if '"action"' in text or "'action'" in text:
                # Find the position
                start = text.find('"action"')
                if start == -1:
                    start = text.find("'action'")
                
                # Search backwards for opening brace
                for i in range(start, -1, -1):
                    if text[i] == '{':
                        # Found opening brace, now find closing
                        brace_count = 0
                        for j in range(i, len(text)):
                            if text[j] == '{':
                                brace_count += 1
                            elif text[j] == '}':
                                brace_count -= 1
                                if brace_count == 0:
                                    # Found matching closing brace
                                    candidate = text[i:j+1]
                                    try:
                                        obj = json.loads(candidate)
                                        # Validate it has required fields
                                        if isinstance(obj, dict) and "action" in obj:
                                            is_valid, _ = ToolCallParser.validate_tool_call(obj)
                                            if is_valid:
                                                return obj
                                    except:
                                        pass
                        break
            
            # Strategy 2: Use regex to find JSON objects
            pattern = r'\{[^{}]*"action"[^{}]*\}'
            matches = re.findall(pattern, text, re.DOTALL)
            for match in matches:
                try:
                    obj = json.loads(match)
                    is_valid, _ = ToolCallParser.validate_tool_call(obj)
                    if is_valid:
                        return obj
                except:
                    pass
            
        except Exception as e:
            if self.config.debug:
                print(f"[DEBUG] Fallback extraction error: {e}")
        
        return None
    
    def _execute_tool_with_retry(self, 
                                 tool_name: str, 
                                 tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """Execute tool with retry on error"""
        max_retry = self.config.max_retry_on_tool_error
        
        for attempt in range(1, max_retry + 1):
            result = self.executor.execute(tool_name, tool_input)
            
            if result.get("success"):
                return result
            
            if attempt < max_retry:
                if self.config.verbose:
                    print(f"\n⚠️  Tool error (attempt {attempt}/{max_retry}): {result.get('error')}")
        
        return result
    
    def _format_tool_result_message(self,
                                    tool_name: str,
                                    tool_input: Dict[str, Any],
                                    tool_result: Dict[str, Any]) -> str:
        """Format tool result as message to send back to DeepSeek"""
        result_text = json.dumps(tool_result, indent=2)
        
        return f"""Tool '{tool_name}' executed successfully.

Result: {result_text}

Based on this result, respond with your next action.

IMPORTANT: Respond with ONLY valid JSON (no other text):
- To call another tool: {{"action": "call", "tool": "name", "input": {{...}}}}
- To give final answer: {{"action": "final", "output": "your answer"}}

Your response (JSON only):"""


# Convenience function
def create_agent(bearer_token: str, 
                config: Optional[AgentConfig] = None) -> AgentWithTools:
    """Create and initialize agent"""
    deepseek = Deepseek(bearer_token)
    return AgentWithTools(deepseek, config=config)
