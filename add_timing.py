"""
Script to add timing and performance metrics to app.py
"""

with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Add timing imports at the top if not already there
if 'import time' not in content:
    content = content.replace('from datetime import datetime', 'from datetime import datetime\nimport time')

# Replace the generate_code function
old_func_start = '@app.route(\'/api/generate-code\', methods=[\'POST\'])\ndef generate_code():\n    global project_history\n    \n    try:'

new_func_start = '''@app.route('/api/generate-code', methods=['POST'])
def generate_code():
    global project_history
    
    start_time = time.time()
    
    try:'''

content = content.replace(old_func_start, new_func_start)

# Add logging after getting parameters
old_check = '''        if not groq_client:
            return jsonify({'error': 'Groq API not initialized'}), 400
        
        # Generate code'''

new_check = '''        if not groq_client:
            return jsonify({'error': 'Groq API not initialized'}), 400
        
        print("\\n" + "="*70)
        print(f"🚀 CODE GENERATION REQUEST")
        print("="*70)
        print(f"📋 Description: {description[:80]}...")
        print(f"🔧 Board: {board}")
        print(f"🧠 Use RAG: {use_rag}")
        print(f"💬 Detailed Comments: {detailed_comments}")
        print("-"*70)
        
        # Generate code
        gen_start = time.time()'''

content = content.replace(old_check, new_check)

# Add RAG logging
content = content.replace(
    '        if use_rag and rag_generator:\n            result = rag_generator.generate_code(description, board)',
    '''        if use_rag and rag_generator:
            print("🔍 Using RAG Engine...")
            result = rag_generator.generate_code(description, board)'''
)

content = content.replace(
    '            metadata = {\'used_rag\': True, \'datasets\': result.get(\'datasets_used\', \'N/A\')}',
    '''            metadata = {'used_rag': True, 'datasets': result.get('datasets_used', 'N/A')}
            print(f"✅ RAG Generation Complete")'''
)

# Add Groq logging
content = content.replace(
    '        else:\n            prompt = f"""Generate complete Arduino C++ code for {board}.',
    '''        else:
            print("🤖 Using Groq AI (llama-3.3-70b-versatile)...")
            prompt = f"""Generate complete Arduino C++ code for {board}.'''
)

# Add token usage logging
old_code_clean = '''            code = chat_completion.choices[0].message.content
            
            # Clean code blocks'''

new_code_clean = '''            code = chat_completion.choices[0].message.content
            
            # Get token usage
            usage = chat_completion.usage
            print(f"📊 Token Usage:")
            print(f"   • Prompt: {usage.prompt_tokens} tokens")
            print(f"   • Completion: {usage.completion_tokens} tokens")
            print(f"   • Total: {usage.total_tokens} tokens")
            
            # Clean code blocks'''

content = content.replace(old_code_clean, new_code_clean)

# Add generation complete and metrics
content = content.replace(
    '            code = code.strip()\n            metadata = {\'used_rag\': False}',
    '''            code = code.strip()
            metadata = {'used_rag': False}
            print(f"✅ AI Generation Complete")
        
        gen_time = time.time() - gen_start
        print(f"⏱️  Generation Time: {gen_time:.2f}s")
        print(f"📝 Code Length: {len(code)} characters")
        print(f"📄 Code Lines: {len(code.splitlines())} lines")'''
)

# Add search timing
old_search = '''        # Automatically search for related resources
        search_results = None
        if HAS_SEARCH:
            try:
                print(f"🔍 Auto-searching for: {description}")
                search_results = SearchTools.search_all_sources(description)
                project['search_results'] = search_results
            except Exception as e:
                print(f"Search error: {e}")'''

new_search = '''        # Automatically search for related resources
        search_results = None
        if HAS_SEARCH:
            try:
                search_start = time.time()
                print("-"*70)
                print(f"🔍 Searching for related resources...")
                search_results = SearchTools.search_all_sources(description)
                search_time = time.time() - search_start
                
                yt_count = len(search_results.get('youtube', []))
                gh_count = len(search_results.get('github', []))
                web_count = len(search_results.get('web', []))
                
                print(f"✅ Search Complete in {search_time:.2f}s")
                print(f"   • YouTube: {yt_count} results")
                print(f"   • GitHub: {gh_count} results")
                print(f"   • Web: {web_count} results")
                
                project['search_results'] = search_results
            except Exception as e:
                print(f"❌ Search error: {e}")'''

content = content.replace(old_search, new_search)

# Add total timing before return
old_return = '''        return jsonify({
            'success': True, 
            'code': code, 
            'project': project,
            'search_results': search_results
        })
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return jsonify({'error': str(e)}), 500'''

new_return = '''        total_time = time.time() - start_time
        print("-"*70)
        print(f"✅ TOTAL REQUEST TIME: {total_time:.2f}s")
        print(f"📊 Performance Breakdown:")
        print(f"   • Code Generation: {gen_time:.2f}s ({(gen_time/total_time)*100:.1f}%)")
        if HAS_SEARCH and search_results:
            print(f"   • Resource Search: {search_time:.2f}s ({(search_time/total_time)*100:.1f}%)")
        print("="*70 + "\\n")
        
        return jsonify({
            'success': True, 
            'code': code, 
            'project': project,
            'search_results': search_results
        })
        
    except Exception as e:
        error_time = time.time() - start_time
        print(f"\\n❌ ERROR after {error_time:.2f}s: {str(e)}\\n")
        return jsonify({'error': str(e)}), 500'''

content = content.replace(old_return, new_return)

# Write the updated content
with open('app.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Timing features added successfully!")
print("🔄 Restart the Flask server to see the changes")
