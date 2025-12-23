#!/usr/bin/env python3

"""
Contoh: Multi-turn conversation dengan context maintenance
Menunjukkan bagaimana library maintain konteks dengan chat_session_id & parent_message_id
"""

from syntax.ai.deepseek import Deepseek
from syntax.ai.response_parser import ResponseParser
import json


def example_conversation():
    """
    Demonstrasi multi-turn conversation dengan PROPER context maintenance
    Setiap message akan di-thread ke message sebelumnya via parent_message_id
    """
    
    bearer_token = 'IUC6dYWimldIolaDbB3hvtlUnWnmhPN8U6UuwfOIdkvYFFmKOk2oMUJ9wAlla221'
    chat = Deepseek(bearer_token)
    
    # STEP 1: Create session DAHULU (REQUIRED untuk maintain context)
    print('=' * 70)
    print('STEP 1: CREATE SESSION')
    print('=' * 70)
    print('Membuat session baru untuk conversation...\n')
    
    session_result = chat.create_session()
    print(f'✓ Session created: {session_result["session_id"]}')
    print(f'✓ Current chat_session_id: {chat.chat_session_id}')
    print(f'✓ Current last_message_id: {chat.last_message_id}')
    
    # Show the structure yang akan dikirim ke API
    print('\nData yang akan dikirim ke API:')
    print('  chat_session_id: akan selalu sama untuk maintain context')
    print('  parent_message_id: akan auto-track dari message sebelumnya\n')
    
    # STEP 2: Turn 1 - Ask pertanyaan pertama
    print('=' * 70)
    print('TURN 1: Pertanyaan Pertama')
    print('=' * 70)
    
    turn1_prompt = "Siapa nama presiden Indonesia sekarang?"
    print(f'Prompt: "{turn1_prompt}"\n')
    
    turn1_result = chat.send_message(
        prompt=turn1_prompt,
        use_last_message_as_parent=True  # Akan None untuk message pertama
    )
    
    if turn1_result['success']:
        print('\nResponse Metadata:')
        print(f"  Chat Session ID: {turn1_result['chat_session_id']}")
        print(f"  Message ID (turn1): {turn1_result['message_id']}")
        print(f"  Parent Message ID (turn1): {turn1_result['parent_message_id']}")
        
        # Parse response
        parser = ResponseParser(turn1_result['data'])
        text = parser.get_text()
        print(f"\n  Response: {text[:200]}...\n")
    
    # STEP 3: Turn 2 - Follow-up question (AKAN AUTO-THREAD)
    print('=' * 70)
    print('TURN 2: Follow-up Question (AUTO-THREAD)')
    print('=' * 70)
    
    turn2_prompt = "Berapa lama dia menjabat?"
    print(f'Prompt: "{turn2_prompt}"\n')
    
    # AUTO-THREADING: last_message_id dari turn1 akan jadi parent_message_id di turn2
    turn2_result = chat.send_message(
        prompt=turn2_prompt,
        use_last_message_as_parent=True  # ← AKAN PAKAI message_id dari turn1 sebagai parent!
    )
    
    if turn2_result['success']:
        print('\nResponse Metadata:')
        print(f"  Chat Session ID: {turn2_result['chat_session_id']} (SAMA dengan turn1)")
        print(f"  Message ID (turn2): {turn2_result['message_id']}")
        print(f"  Parent Message ID (turn2): {turn2_result['parent_message_id']} (← dari turn1!)")
        
        parser = ResponseParser(turn2_result['data'])
        text = parser.get_text()
        print(f"\n  Response: {text[:200]}...\n")
        
        print('✓ Turn 2 akan di-thread ke Turn 1 di Deepseek server!')
    
    # STEP 4: Turn 3 - Another question (AKAN AUTO-THREAD)
    print('=' * 70)
    print('TURN 3: New Question (AUTO-THREAD)')
    print('=' * 70)
    
    turn3_prompt = "Apa program utamanya?"
    print(f'Prompt: "{turn3_prompt}"\n')
    
    # AUTO-THREADING: last_message_id dari turn2 akan jadi parent_message_id di turn3
    turn3_result = chat.send_message(
        prompt=turn3_prompt,
        use_last_message_as_parent=True  # ← AKAN PAKAI message_id dari turn2 sebagai parent!
    )
    
    if turn3_result['success']:
        print('\nResponse Metadata:')
        print(f"  Chat Session ID: {turn3_result['chat_session_id']} (SAMA)")
        print(f"  Message ID (turn3): {turn3_result['message_id']}")
        print(f"  Parent Message ID (turn3): {turn3_result['parent_message_id']} (← dari turn2!)")
        
        parser = ResponseParser(turn3_result['data'])
        text = parser.get_text()
        print(f"\n  Response: {text[:200]}...\n")
        
        print('✓ Turn 3 akan di-thread ke Turn 2 di Deepseek server!')
    
    # STEP 5: Show conversation history
    print('=' * 70)
    print('CONVERSATION HISTORY (di library)')
    print('=' * 70)
    
    print(f'\nTotal messages: {len(chat.message_history)}\n')
    
    for i, msg in enumerate(chat.message_history, 1):
        print(f'[Message {i}]')
        print(f'  Prompt: {msg["prompt"]}')
        print(f'  Message ID: {msg["message_id"]}')
        print(f'  Parent ID: {msg["parent_message_id"]}')
        print()
    
    # STEP 6: Show conversation tree
    print('=' * 70)
    print('CONVERSATION THREADING TREE')
    print('=' * 70)
    print('\nDi Deepseek server, conversation structure akan seperti:\n')
    
    print('Turn 1')
    print('  message_id: ' + str(chat.message_history[0]['message_id']))
    print('  parent_message_id: ' + str(chat.message_history[0]['parent_message_id']))
    print('  ↓')
    print('Turn 2')
    print('  message_id: ' + str(chat.message_history[1]['message_id']))
    print('  parent_message_id: ' + str(chat.message_history[1]['parent_message_id']))
    print('  ↓')
    print('Turn 3')
    print('  message_id: ' + str(chat.message_history[2]['message_id']))
    print('  parent_message_id: ' + str(chat.message_history[2]['parent_message_id']))
    
    print('\n✓ Server knows the conversation chain!')
    print('✓ Context maintained throughout conversation!')
    
    # STEP 7: Show the actual POST data structure
    print('\n' + '=' * 70)
    print('ACTUAL POST DATA SENT TO DEEPSEEK API')
    print('=' * 70)
    
    print('\nTurn 1 POST data:')
    print(json.dumps({
        'chat_session_id': chat.chat_session_id,
        'parent_message_id': chat.message_history[0]['parent_message_id'],
        'prompt': chat.message_history[0]['prompt'],
        'ref_file_ids': [],
        'thinking_enabled': False,
        'search_enabled': False
    }, indent=2))
    
    print('\nTurn 2 POST data:')
    print(json.dumps({
        'chat_session_id': chat.chat_session_id,
        'parent_message_id': chat.message_history[1]['parent_message_id'],  # ← From turn 1!
        'prompt': chat.message_history[1]['prompt'],
        'ref_file_ids': [],
        'thinking_enabled': False,
        'search_enabled': False
    }, indent=2))
    
    print('\nTurn 3 POST data:')
    print(json.dumps({
        'chat_session_id': chat.chat_session_id,
        'parent_message_id': chat.message_history[2]['parent_message_id'],  # ← From turn 2!
        'prompt': chat.message_history[2]['prompt'],
        'ref_file_ids': [],
        'thinking_enabled': False,
        'search_enabled': False
    }, indent=2))


def example_multiple_sessions():
    """
    Contoh: Multiple conversations dalam satu program
    Setiap conversation punya session_id sendiri
    """
    
    print('\n\n' + '=' * 70)
    print('EXAMPLE: MULTIPLE SESSIONS')
    print('=' * 70)
    
    bearer_token = 'IUC6dYWimldIolaDbB3hvtlUnWnmhPN8U6UuwfOIdkvYFFmKOk2oMUJ9wAlla221'
    
    # Conversation 1
    print('\n📌 Starting Conversation 1...\n')
    chat1 = Deepseek(bearer_token)
    chat1.create_session()
    print(f'Chat1 Session ID: {chat1.chat_session_id}')
    
    # Conversation 2 (DIFFERENT session)
    print('\n📌 Starting Conversation 2...\n')
    chat2 = Deepseek(bearer_token)
    chat2.create_session()
    print(f'Chat2 Session ID: {chat2.chat_session_id}')
    
    print(f'\n✓ Chat1 and Chat2 have DIFFERENT session IDs')
    print(f'✓ Messages tidak akan tercampur antar conversation')


if __name__ == "__main__":
    print('\n' + '╔' + '='*68 + '╗')
    print('║' + '  CONVERSATION CONTEXT MAINTENANCE - FULL EXAMPLE'.center(68) + '║')
    print('╚' + '='*68 + '╝\n')
    
    print('IMPORTANT:')
    print('1. create_session() HARUS dipanggil DAHULU')
    print('2. chat_session_id akan SAMA untuk semua messages dalam conversation')
    print('3. parent_message_id akan auto-track untuk maintain context')
    print('4. Library akan auto-extract message_id untuk next parent')
    print()
    
    # Note: Replace dengan actual token untuk test
    print('📝 Note: Ganti YOUR_BEARER_TOKEN_HERE dengan actual token untuk run')
    print('⚠️  Ini adalah example struktur, belum bisa run tanpa token\n')
    
    # example_conversation()
    # example_multiple_sessions()
