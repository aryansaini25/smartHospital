import os

EXCLUDE_DIRS = {'venv', '.git', '__pycache__', '.gemini', 'db.sqlite3', '.env'}
REPLACEMENTS = {
    '₹': '$',
    'Rs.': '$',
    'Rs ': '$ ',
    'INR': 'USD'
}

def replace_currency_in_files():
    count = 0
    modified_files = []
    
    for root, dirs, files in os.walk('.'):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS and not d.startswith('.')]
        
        for file in files:
            # Only process source/template files
            if not file.endswith(('.html', '.js', '.py', '.css')):
                continue
                
            file_path = os.path.join(root, file)
            # Skip the scratch scripts to avoid self-replacement
            if 'scratch' in file_path:
                continue
                
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                updated = False
                new_content = content
                for old_val, new_val in REPLACEMENTS.items():
                    if old_val in new_content:
                        new_content = new_content.replace(old_val, new_val)
                        updated = True
                
                if updated:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(new_content)
                    count += 1
                    modified_files.append(file_path)
            except (UnicodeDecodeError, PermissionError) as e:
                continue
                
    return count, modified_files

if __name__ == '__main__':
    count, files = replace_currency_in_files()
    print(f"Successfully processed files. Modified {count} files:")
    for f in files:
        print(f" - {f}")
