#!/usr/bin/env python3

import json
import base64
import struct
import requests
import time
import logging
from urllib.parse import urlparse
from pathlib import Path
from typing import Optional, Dict, Any, List, Tuple

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Try to import wasmtime, but make it optional for Android/Termux compatibility
try:
    from wasmtime import Module, Store, Instance
    WASMTIME_AVAILABLE = True
except (ImportError, OSError) as e:
    WASMTIME_AVAILABLE = False
    WASMTIME_ERROR = str(e)

# Import our custom modules
try:
    from .response_parser import ResponseParser, parse_response
except ImportError:
    ResponseParser = None  # type: ignore
    parse_response = None  # type: ignore

try:
    from .error_handler import ErrorHandler, RetryConfig, retry_on_error
except ImportError:
    ErrorHandler = None  # type: ignore
    RetryConfig = None  # type: ignore
    retry_on_error = None  # type: ignore


class DeepSeekHash:
    def __init__(self) -> None:
        self.store: Store | None = None
        self.instance: Instance | None = None
        self.offset: int = 0
        
    def encode_string(self, text: str, allocate_func, reallocate_func=None) -> int:
        """Encode string ke WASM memory"""
        if not reallocate_func:
            encoded = text.encode('utf-8')
            ptr = allocate_func(self.store, len(encoded), 1) & 0xFFFFFFFF
            
            memory = self.instance.exports(self.store)["memory"]
            data = memory.data_ptr(self.store)
            for i, byte in enumerate(encoded):
                data[ptr + i] = byte
            
            self.offset = len(encoded)
            return ptr
        
        str_length = len(text)
        ptr = allocate_func(self.store, str_length, 1) & 0xFFFFFFFF
        
        memory = self.instance.exports(self.store)["memory"]
        data = memory.data_ptr(self.store)
        ascii_length = 0
        
        for i, char in enumerate(text):
            if ord(char) > 127:
                break
            data[ptr + i] = ord(char)
            ascii_length += 1
        
        if ascii_length != str_length:
            if ascii_length > 0:
                text = text[ascii_length:]
            
            new_size = ascii_length + len(text) * 3
            ptr = reallocate_func(self.store, ptr, str_length, new_size, 1) & 0xFFFFFFFF
            
            remaining = text.encode('utf-8')
            data = memory.data_ptr(self.store)
            for i, byte in enumerate(remaining):
                data[ptr + ascii_length + i] = byte
            
            ascii_length += len(remaining)
            ptr = reallocate_func(self.store, ptr, new_size, ascii_length, 1) & 0xFFFFFFFF
        
        self.offset = ascii_length
        return ptr
    
    def calculate_hash(self, algorithm, challenge, salt, difficulty, expire_at):
        """Calculate POW hash"""
        if algorithm != 'DeepSeekHashV1':
            raise ValueError(f'Unsupported algorithm: {algorithm}')
        
        prefix = f"{salt}_{expire_at}_"
        
        # Get WASM functions from exports
        exports = self.instance.exports(self.store)
        
        wbindgen_add_to_stack_pointer = exports['__wbindgen_add_to_stack_pointer']
        wbindgen_export_0 = exports['__wbindgen_export_0']
        wbindgen_export_1 = exports['__wbindgen_export_1']
        wasm_solve = exports['wasm_solve']
        memory = exports['memory']
        
        # Allocate stack space
        retptr = wbindgen_add_to_stack_pointer(self.store, -16)
        
        # Encode challenge string
        ptr0 = self.encode_string(challenge, wbindgen_export_0, wbindgen_export_1)
        len0 = self.offset
        
        # Encode prefix string
        ptr1 = self.encode_string(prefix, wbindgen_export_0, wbindgen_export_1)
        len1 = self.offset
        
        # Call WASM solve (difficulty as float64)
        wasm_solve(self.store, retptr, ptr0, len0, ptr1, len1, float(difficulty))
        
        # Read results from memory
        data = memory.data_ptr(self.store)
        
        status_bytes = bytes([data[retptr + i] for i in range(4)])
        value_bytes = bytes([data[retptr + 8 + i] for i in range(8)])
        
        status = struct.unpack('<i', status_bytes)[0]
        value = struct.unpack('<d', value_bytes)[0]
        
        # Release stack space
        wbindgen_add_to_stack_pointer(self.store, 16)
        
        if status == 0:
            return None
        
        return value
    
    def init(self, wasm_path):
        """Initialize WASM module"""
        wasm_file = Path(wasm_path)
        if not wasm_file.exists():
            raise FileNotFoundError(f"WASM file not found: {wasm_path}")
        
        wasm_bytes = wasm_file.read_bytes()      
        self.store = Store()
        module = Module(self.store.engine, wasm_bytes)
        self.instance = Instance(self.store, module, [])
        
        return self.instance


def solve_pow_challenge(challenge_data):
    algorithm = challenge_data['algorithm']
    challenge = challenge_data['challenge']
    salt = challenge_data['salt']
    signature = challenge_data['signature']
    difficulty = challenge_data['difficulty']
    expire_at = challenge_data['expire_at']
    target_path = challenge_data['target_path']
    
    deep_seek_hash = DeepSeekHash()
    wasm_path = Path(__file__).parent / 'sha3_wasm_bg.7b9ca65ddd.wasm'
    
    deep_seek_hash.init(str(wasm_path))
    
    answer = deep_seek_hash.calculate_hash(
        algorithm,
        challenge,
        salt,
        difficulty,
        expire_at
    )
    
    response_obj = {
        'algorithm': algorithm,
        'challenge': challenge,
        'salt': salt,
        'answer': answer,
        'signature': signature,
        'target_path': target_path
    }
    
    json_str = json.dumps(response_obj)
    base64_response = base64.b64encode(json_str.encode()).decode()    
    return response_obj, base64_response


class Requests:
    
    def __init__(self):
        self.session = requests.Session()
        self.cookies = {}
    
    def curl(self, url, http_header=None, post_data=None, follow=True, proxy=None):
        headers = {}

        if http_header:
            for header in http_header:
                if ': ' in header:
                    key, value = header.split(': ', 1)
                    headers[key] = value
        
        parsed = urlparse(url)
        if parsed.hostname and 'Host' not in headers:
            headers['Host'] = parsed.hostname
        
        # Setup proxy
        proxies = None
        if proxy:
            proxies = {
                'http': proxy,
                'https': proxy
            }
        
        try:
            # Make request
            if post_data is not None:
                if isinstance(post_data, dict):
                    response = self.session.post(
                        url,
                        json=post_data,
                        headers=headers,
                        allow_redirects=follow,
                        proxies=proxies,
                        timeout=60,
                        verify=False
                    )
                else:
                    response = self.session.post(
                        url,
                        data=post_data,
                        headers=headers,
                        allow_redirects=follow,
                        proxies=proxies,
                        timeout=60,
                        verify=False
                    )
            else:
                response = self.session.get(
                    url,
                    headers=headers,
                    allow_redirects=follow,
                    proxies=proxies,
                    timeout=60,
                    verify=False
                )
            
            # Build header string
            header_str = f"{response.status_code} {response.reason}\r\n"
            for k, v in response.headers.items():
                header_str += f"{k}: {v}\r\n"
            
            return [header_str, response.text]
            
        except Exception as e:
            return f"Curl Error: {str(e)}"


class Deepseek:
    """Deepseek API Client dengan Error Handling & Message Threading"""
    
    def __init__(self, bearer_token: str, retry_config: Optional[Any] = None) -> None:
        self.modul = Requests()
        self.bearer = bearer_token
        self.url_chat = 'api/v0/chat/completion'
        self.endpoint = 'https://chat.deepseek.com/'
        self.chat_session_id: Optional[str] = None
        self.last_message_id: Optional[int] = None  # Track untuk parent_message_id (int type dari API)
        self.message_history: List[Dict[str, Any]] = []  # Store message history untuk reference
        
        # Setup error handler dengan retry config
        if RetryConfig:
            self.retry_config = retry_config or RetryConfig(
                max_retries=3,
                initial_delay=1.0,
                max_delay=30.0
            )
            self.error_handler = ErrorHandler(self.retry_config)
        else:
            self.error_handler = None
    
    def create_session(self) -> Dict[str, Any]:
        """Create new chat session dan auto-store session_id untuk reuse"""
        headers = [
            'x-client-platform: android',
            'x-client-version: 1.5.5',
            'x-client-locale: id',
            'x-client-bundle-id: com.deepseek.chat',
            'user-agent: DeepSeek/1.5.5 Android/29',
            f'authorization: Bearer {self.bearer}',
            'accept: application/json'
        ]
        
        url = f'{self.endpoint}api/v0/chat_session/create'
        response = self.modul.curl(url, headers, {})
        
        if isinstance(response, str):
            raise Exception(response)
        
        _, body = response
        data = json.loads(body)
        
        session_data = data['data']['biz_data']
        self.chat_session_id = session_data.get('id')
        self.last_message_id = None  # Reset message tracking untuk session baru
        self.message_history = []
        
        logger.info(f"✅ Session created: {self.chat_session_id}")
        
        return {
            'success': True,
            'session_id': self.chat_session_id,
            'session_data': session_data
        }
    
    def solve_challenge(self):
        headers = [
            'User-Agent: DeepSeek/1.5.5 Android/29',
            'Accept: application/json',
            'Accept-Encoding: gzip',
            'Content-Type: application/json',
            'x-client-platform: android',
            'x-client-version: 1.5.5',
            'x-client-locale: id',
            'x-client-bundle-id: com.deepseek.chat',
            f'authorization: Bearer {self.bearer}',
            'accept-charset: UTF-8'
        ]
        
        url = f'{self.endpoint}api/v0/chat/create_pow_challenge'
        post_data = '{"target_path":"/api/v0/chat/completion"}'
        
        response = self.modul.curl(url, headers, post_data)
        
        if isinstance(response, str):
            raise Exception(response)
        
        _, body = response
        data = json.loads(body)
        
        challenge_data = data.get('data', {}).get('biz_data', {}).get('challenge', data)
        return challenge_data
    
    
    def solve_and_get_pow_answer(self):
        """Solve POW challenge dan dapatkan answer untuk dikirim ke server"""
        try:
            print('📋 Getting POW challenge...')
            challenge_data = self.solve_challenge()
            
            print('🔐 Solving POW challenge...')
            response_obj, base64_response = solve_pow_challenge(challenge_data)
            
            return {
                'success': True,
                'response_obj': response_obj,
                'base64_response': base64_response
            }
        except Exception as e:
            print(f'❌ Error solving POW: {e}')
            return {
                'success': False,
                'error': str(e)
            }
    
    def upload_file(self, file_path: str) -> Dict[str, Any]:
        """
        Upload file ke Deepseek API untuk digunakan dalam chat
        
        Args:
            file_path: Path ke file yang akan diupload
        
        Returns:
            Dict dengan:
            - success: bool
            - file_id: ID file dari API (untuk ref_file_ids)
            - file_info: Informasi lengkap file dari response
            - error: Error message jika gagal
        
        Example:
            chat = Deepseek(token)
            result = chat.upload_file('/path/to/image.jpg')
            if result['success']:
                chat.send_message("Analisis gambar ini", ref_file_ids=[result['file_id']])
        """
        try:
            file_path_obj = Path(file_path)
            if not file_path_obj.exists():
                return {
                    'success': False,
                    'error': f'File tidak ditemukan: {file_path}'
                }
            
            file_size = file_path_obj.stat().st_size
            file_name = file_path_obj.name
            
            logger.info(f'📤 Uploading file: {file_name} ({file_size} bytes)...')
            
            # Solve POW challenge untuk file upload endpoint
            logger.info('⚙️  Solving POW challenge untuk file upload...')
            pow_result = self.solve_and_get_pow_answer()
            
            if not pow_result['success']:
                return {
                    'success': False,
                    'error': f"Failed to solve POW challenge: {pow_result.get('error')}"
                }
            
            base64_response = pow_result['base64_response']
            
            # Prepare headers untuk file upload
            headers = [
                f'x-ds-pow-response: {base64_response}',
                f'x-file-size: {file_size}',
                'x-thinking-enabled: 0',
                'x-client-platform: android',
                'x-client-version: 1.5.5',
                'x-client-locale: id',
                'x-client-bundle-id: com.deepseek.chat',
                'user-agent: DeepSeek/1.5.5 Android/29',
                f'authorization: Bearer {self.bearer}',
                'accept: application/json',
                'accept-charset: UTF-8',
                'content-type: multipart/form-data'
            ]
            
            # Prepare multipart form data
            files = {
                'file': (file_name, open(file_path, 'rb'), 'application/octet-stream')
            }
            
            url = f'{self.endpoint}api/v0/file/upload_file'
            
            # Manual multipart handling dengan requests
            logger.info(f'📨 Sending file to {url}...')
            
            # Use requests directly untuk handle multipart dengan file
            file_obj = open(file_path, 'rb')
            try:
                # Build headers dict
                headers_dict = {}
                for header in headers:
                    if ': ' in header:
                        key, value = header.split(': ', 1)
                        headers_dict[key] = value
                
                response = self.modul.session.post(
                    url,
                    files=files,
                    headers=headers_dict,
                    timeout=60,
                    verify=False
                )
                
                response_data = response.json()
                
                # Parse response
                if response_data.get('code') == 0:
                    file_info = response_data.get('data', {}).get('biz_data', {})
                    file_id = file_info.get('id')
                    
                    logger.info(f'✅ File uploaded successfully!')
                    logger.info(f"   File ID: {file_id}")
                    logger.info(f"   File Name: {file_info.get('file_name')}")
                    logger.info(f"   File Size: {file_info.get('file_size')} bytes")
                    
                    return {
                        'success': True,
                        'file_id': file_id,
                        'file_info': file_info,
                        'data': response_data
                    }
                else:
                    error_msg = response_data.get('msg', 'Unknown error')
                    return {
                        'success': False,
                        'error': f"API error: {error_msg}",
                        'response': response_data
                    }
            finally:
                file_obj.close()
        
        except Exception as error:
            logger.error(f'❌ Error uploading file: {error}')
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'error': str(error)
            }
    
    
    def send_message(self, prompt: str, chat_session_id: Optional[str] = None, 
                    parent_message_id: Optional[int] = None, 
                    thinking_enabled: bool = False, search_enabled: bool = False,
                    use_last_message_as_parent: bool = True,
                    ref_file_ids: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Send message to Deepseek dengan auto parent_message_id tracking & file upload support
        
        IMPORTANT: Must call create_session() first atau pass chat_session_id!
        
        Args:
            prompt: Message untuk dikirim
            chat_session_id: Session ID (auto create jika tidak ada)
            parent_message_id: Parent message ID untuk threading 
                               (auto use last_message_id if use_last_message_as_parent=True)
            thinking_enabled: Enable AI thinking
            search_enabled: Enable search
            use_last_message_as_parent: Auto use last_message_id sebagai parent_message_id
            ref_file_ids: List of file IDs untuk references (dari upload_file() method)
        
        Returns:
            Dict dengan:
            - success: bool
            - data: API response events
            - chat_session_id: Current session ID (untuk track conversation)
            - message_id: Message ID dari response (untuk next message parent_message_id)
            - parent_message_id: Parent message ID yang digunakan
        
        Example:
            chat = Deepseek(token)
            
            # Turn 1: Create session dan send message
            r1 = chat.send_message("Pertanyaan 1")
            print(f"Session: {r1['chat_session_id']}")
            print(f"Message ID: {r1['message_id']}")
            
            # Turn 2: Auto-thread ke message 1 (same session, auto parent)
            r2 = chat.send_message("Pertanyaan 2", use_last_message_as_parent=True)
            # POST data akan: {"chat_session_id": "...", "parent_message_id": message_id_dari_r1}
            
            # Turn 3: With file upload
            upload_result = chat.upload_file("/path/to/image.jpg")
            r3 = chat.send_message(
                "Analisis gambar ini", 
                ref_file_ids=[upload_result['file_id']]
            )
            # POST data: {"chat_session_id": "...", "ref_file_ids": ["file-xxx"]}
        """
        try:
            # Setup session HARUS ADA
            if not chat_session_id and not self.chat_session_id:
                logger.info('📝 Creating new chat session (REQUIRED for context)...')
                self.create_session()
                chat_session_id = self.chat_session_id
            elif chat_session_id:
                self.chat_session_id = chat_session_id
            else:
                chat_session_id = self.chat_session_id
            
            # Auto-track parent_message_id dari last message untuk maintain conversation context
            if use_last_message_as_parent and parent_message_id is None:
                parent_message_id = self.last_message_id
                if parent_message_id:
                    logger.info(f"📌 Auto-threading to parent message: {parent_message_id}")
            
            logger.info('⚙️  Solving POW challenge for chat...')
            pow_result = self.solve_and_get_pow_answer()
            
            if not pow_result['success']:
                return {
                    'success': False,
                    'error': f"Failed to solve POW challenge: {pow_result.get('error')}"
                }
            
            base64_response = pow_result['base64_response']
            
            # Prepare chat message
            chat_data = {
                'chat_session_id': chat_session_id,
                'parent_message_id': parent_message_id,
                'prompt': prompt,
                'ref_file_ids': ref_file_ids or [],
                'thinking_enabled': thinking_enabled,
                'search_enabled': search_enabled
            }
            
            # Prepare headers dengan POW response
            headers = [
                f'x-ds-pow-response: {base64_response}',
                'x-client-platform: android',
                'x-client-version: 1.5.5',
                'x-client-locale: id',
                'x-client-bundle-id: com.deepseek.chat',                
                'user-agent: DeepSeek/1.5.5 Android/29',
                f'authorization: Bearer {self.bearer}',
                'accept: application/json',
                'accept-charset: UTF-8',
                'content-type: application/json'
            ]
            
            logger.info(f'\n📨 Sending message: "{prompt}"')
            
            # Send chat request dengan retry logic
            url = f'{self.endpoint}api/v0/chat/completion'
            
            if self.error_handler:
                response = self.error_handler.execute_with_retry(
                    self.modul.curl, url, headers, chat_data
                )
            else:
                response = self.modul.curl(url, headers, chat_data)
            
            if isinstance(response, str):
                return {
                    'success': False,
                    'error': response
                }
            
            response_headers, body = response
            
            # Parse Server-Sent Events (text/event-stream) response
            # FIXED: Handle multiple data: lines per event (accumulate them)
            logger.debug('Parsing Server-Sent Events response...')
            
            events: List[Dict[str, Any]] = []
            current_event: Optional[Dict[str, Any]] = None
            
            for line in body.strip().split('\n'):
                if line.startswith('event:'):
                    if current_event:
                        events.append(current_event)
                    event_type = line.replace('event:', '').strip()
                    current_event = {'type': event_type, 'data_list': []}
                elif line.startswith('data:') and current_event:
                    data_str = line.replace('data:', '').strip()
                    try:
                        data_obj = json.loads(data_str)
                        current_event['data_list'].append(data_obj)
                    except json.JSONDecodeError:
                        current_event['data_list'].append(data_str)
            
            if current_event:
                events.append(current_event)
            
            # Restructure events to consolidate data_list into single data field
            for event in events:
                data_list = event.pop('data_list', [])
                if len(data_list) == 1:
                    event['data'] = data_list[0]
                elif len(data_list) > 1:
                    # Multiple data items in one event - keep as list
                    event['data'] = data_list
                else:
                    event['data'] = None
            
            response_data = {'events': events}
            
            # Extract response_message_id dari event 'ready' untuk next call (PENTING untuk threading)
            extracted_message_id: Optional[int] = None
            if ResponseParser:
                try:
                    parser = ResponseParser(response_data)
                    extracted_id = parser.get_message_id()
                    if extracted_id is not None:
                        try:
                            extracted_message_id = int(extracted_id)
                            self.last_message_id = extracted_message_id
                            logger.info(f"✓ Extracted response_message_id: {extracted_message_id}")
                        except (ValueError, TypeError):
                            logger.warning(f"Could not convert response_message_id to int: {extracted_id}")
                except Exception as e:
                    logger.warning(f"Could not extract response_message_id: {e}")
            
            # Store message in history untuk reference
            self.message_history.append({
                'prompt': prompt,
                'message_id': extracted_message_id,
                'parent_message_id': parent_message_id,
                'response_data': response_data
            })
            
            logger.info('\n✅ Message sent successfully!\n')
            logger.info('📤 Response & Context Summary:')
            logger.info(f"   Total Events: {len(events)}")
            logger.info(f"   Session ID: {chat_session_id}")
            logger.info(f"   Message ID (current): {extracted_message_id}")
            logger.info(f"   Parent Message ID (used): {parent_message_id}")
            logger.info(f"   Next parent will be: {self.last_message_id}")
            
            return {
                'success': True,
                'data': response_data,
                'chat_session_id': chat_session_id,
                'message_id': extracted_message_id,
                'parent_message_id': parent_message_id
            }
            
        except Exception as error:
            print(f'\n❌ Error sending message: {error}')
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'error': str(error)
            }
