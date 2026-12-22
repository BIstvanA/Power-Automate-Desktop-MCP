from pad_mcp.windows import Windows
from pad_mcp.config import load_settings

settings = load_settings()
windows = Windows(settings)
win_list = windows.list_windows()
print('Windows found:', len(win_list.get('windows', [])))
for w in win_list.get('windows', []):
    hwnd = w.get('hwnd', '')
    title = w.get('title', '')[:50] if w.get('title') else 'N/A'
    print(f"  hwnd={hwnd}, title={title}")