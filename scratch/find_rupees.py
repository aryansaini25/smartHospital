import os

EXCLUDE_DIRS = {'venv', '.git', '__pycache__', '.gemini', 'db.sqlite3', '.env'}
PATTERNS = ['₹', 'Rs.', 'INR']

def scan_files():
    matches = []
    for root, dirs, files in os.walk('.'):
        # Exclude directories in-place
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS and not d.startswith('.')]
        
        for file in files:
            file_path = os.path.join(root, file)
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    for i, line in enumerate(f, 1):
                        for pattern in PATTERNS:
                            if pattern in line:
                                matches.append({
                                    'path': file_path,
                                    'line_num': i,
                                    'line_content': line.strip(),
                                    'matched': pattern
                                })
            except (UnicodeDecodeError, PermissionError):
                # Skip binary files or unreadable files
                continue
    return matches

if __name__ == '__main__':
    results = scan_files()
    print(f"Found {len(results)} matches:")
    for res in results:
        safe_content = res['line_content'].replace('₹', '[RUPEE_SYMBOL]')
        safe_matched = res['matched'].replace('₹', '[RUPEE_SYMBOL]')
        print(f"{res['path']}:{res['line_num']} [{safe_matched}] -> {safe_content}")
