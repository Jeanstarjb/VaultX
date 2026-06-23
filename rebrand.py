import os

def replace_in_file(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    except UnicodeDecodeError:
        return # Skip binary files

    new_content = content
    replacements = {
        'vaultx': 'vaultx',
        'vaultx': 'vaultx',
        'VaultX': 'VaultX',
        'VaultX': 'VaultX'
    }

    for old, new in replacements.items():
        new_content = new_content.replace(old, new)

    if content != new_content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Updated: {filepath}")

def main():
    for root, dirs, files in os.walk('.'):
        if '.git' in root or 'node_modules' in root or '.github' in root:
            continue
        for file in files:
            if file.endswith(('.py', '.md', '.yml', '.yaml', '.toml', '.txt', '.cfg', '.rc', '.json', '.spec')):
                replace_in_file(os.path.join(root, file))

if __name__ == '__main__':
    main()
