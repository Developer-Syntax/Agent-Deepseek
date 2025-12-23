#!/usr/bin/env python3

import json
from typing import Dict, List, Any, Optional


class ResponseParser:
    
    def __init__(self, response_data: Dict[str, Any]) -> None:
        self.events = response_data.get('events', [])
        self.total_events = len(self.events)
    
    def get_text(self) -> str:
        texts: List[str] = []
        
        for event in self.events:
            if event.get('type') == 'update_session' and event.get('data'):
                data = event.get('data')
                if isinstance(data, list):
                    for item in data:
                        # Handle batch update with multiple sub-items
                        if isinstance(item, dict) and 'v' in item and isinstance(item['v'], list) and item.get('o') == 'BATCH':
                            # Item has array of updates
                            for sub_item in item['v']:
                                if isinstance(sub_item, dict):
                                    # Check if this is a fragment append
                                    if sub_item.get('p') == 'fragments' and isinstance(sub_item.get('v'), list):
                                        for frag in sub_item['v']:
                                            if isinstance(frag, dict) and 'content' in frag:
                                                texts.append(frag['content'])
                                    # Otherwise try normal extraction
                                    else:
                                        text = self._extract_text_from_event(sub_item)
                                        if text:
                                            texts.append(text)
                        # Special: Handle fragment APPEND operations at top level
                        elif isinstance(item, dict) and 'p' in item and item.get('p') == 'fragments' and item.get('o') == 'APPEND':
                            # This item has 'v' which is list of fragments to append
                            frags = item.get('v', [])
                            if isinstance(frags, list):
                                for frag in frags:
                                    if isinstance(frag, dict) and 'content' in frag:
                                        texts.append(frag['content'])
                        # Handle path-based content APPEND
                        elif isinstance(item, dict) and 'p' in item and 'content' in item.get('p', '') and item.get('o') == 'APPEND':
                            if 'v' in item and isinstance(item['v'], str):
                                texts.append(item['v'])
                        else:
                            text = self._extract_text_from_event(item)
                            if text:
                                texts.append(text)
                else:
                    text = self._extract_text_from_event(data)
                    if text:
                        texts.append(text)
        
        # Remove "FINISHED" status that appears at end
        result = ''.join(texts).strip()
        # Clean up trailing status markers
        if '"FINISHED"' in result or 'FINISHED' in result:
            # Try to keep only JSON part
            if '}' in result:
                last_brace = result.rfind('}')
                result = result[:last_brace+1]
        
        return result
    
    def get_thinking(self) -> str:
        thinking_blocks: List[str] = []
        
        for event in self.events:
            if event.get('type') == 'data' and event.get('data'):
                thinking = self._extract_thinking_from_event(event['data'])
                if thinking:
                    thinking_blocks.append(thinking)
        
        return ''.join(thinking_blocks).strip()
    
    def get_code_blocks(self) -> List[Dict[str, str]]:
        code_blocks: List[Dict[str, str]] = []
        current_block: Optional[Dict[str, str]] = None
        
        for event in self.events:
            if event.get('type') == 'data' and event.get('data'):
                data = event['data']

                if isinstance(data, dict):
                    text = self._extract_text_from_event(data)
                    
                    if text.startswith('```'):
                        if current_block is None:
                            lang = text.split('\n')[0].replace('```', '').strip()
                            current_block = {'language': lang, 'code': ''}
                        else:
                            if current_block:
                                code_blocks.append(current_block)
                                current_block = None
                    elif current_block is not None:
                        current_block['code'] += text
        if current_block:
            code_blocks.append(current_block)
        
        return code_blocks
    
    def get_message_id(self) -> Optional[int]:
        for event in self.events:
            if event.get('type') == 'ready' and event.get('data'):
                data = event['data']
                if isinstance(data, dict) and 'response_message_id' in data:
                    return data['response_message_id']
        
        return None
    
    def get_raw_events(self) -> List[Dict[str, Any]]:
        return self.events
    
    def get_summary(self) -> Dict[str, Any]:
        return {
            'total_events': self.total_events,
            'text_length': len(self.get_text()),
            'thinking_length': len(self.get_thinking()),
            'code_blocks': len(self.get_code_blocks()),
            'has_message_id': self.get_message_id() is not None,
            'message_id': self.get_message_id()
        }
    
    def pretty_print(self) -> str:
        text = self.get_text()
        thinking = self.get_thinking()
        code_blocks = self.get_code_blocks()
        
        output = []
        
        if thinking:
            output.append("💭 **THINKING PROCESS:**")
            output.append("-" * 50)
            output.append(thinking)
            output.append("")
        
        if text:
            output.append("🤖 **RESPONSE:**")
            output.append("-" * 50)
            output.append(text)
            output.append("")
        
        if code_blocks:
            output.append("💻 **CODE BLOCKS:**")
            output.append("-" * 50)
            for i, block in enumerate(code_blocks, 1):
                output.append(f"\n[Block {i}] Language: {block.get('language', 'unknown')}")
                output.append(block.get('code', ''))
            output.append("")
        
        return '\n'.join(output)
    
    @staticmethod
    def _extract_text_from_event(data: Any) -> str:
        """Extract text dari various event data formats
        Handles fragment-based updates from DeepSeek where content is spread across multiple updates
        """
        if isinstance(data, str):
            return data
        
        if isinstance(data, dict):
            # Check for path-based update (fragment append)
            if 'p' in data and 'v' in data:
                path = data.get('p', '')
                # If this is a fragment content update, extract the value
                if 'content' in path and isinstance(data['v'], str):
                    return data['v']
            
            # Check for direct value field
            if 'v' in data:
                v = data['v']
                if isinstance(v, str):
                    return v
                elif isinstance(v, dict) and 'v' in v:
                    return str(v['v'])
                elif isinstance(v, list):
                    # Handle array of updates
                    texts = []
                    for item in v:
                        if isinstance(item, dict):
                            # Recursively extract from each item
                            text = ResponseParser._extract_text_from_event(item)
                            if text:
                                texts.append(text)
                    return ''.join(texts)
            
            # Check for nested response object with fragments
            if 'response' in data and isinstance(data['response'], dict):
                response_obj = data['response']
                if 'fragments' in response_obj and isinstance(response_obj['fragments'], list):
                    texts = []
                    for fragment in response_obj['fragments']:
                        if isinstance(fragment, dict) and 'content' in fragment:
                            texts.append(fragment['content'])
                    return ''.join(texts)
        
        return ''
    
    @staticmethod
    def _extract_thinking_from_event(data: Any) -> str:
        if isinstance(data, dict):
            text = ResponseParser._extract_text_from_event(data)
            if '<think' in text.lower() or 'thinking' in text.lower():
                return text
        
        return ''

def parse_response(response: Dict[str, Any]) -> ResponseParser:   
    if response.get('success'):
        return ResponseParser(response.get('data', {}))
    
    raise ValueError(f"Cannot parse failed response: {response.get('error')}")
