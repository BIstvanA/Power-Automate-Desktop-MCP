from pad_mcp.catalog import Catalog
from pad_mcp.config import load_settings
from pad_mcp.windows import Windows

settings = load_settings()
windows = Windows(settings)
catalog = Catalog(windows, settings)

# Search for Notepad-related actions
results = catalog.search_actions(query='Notepad', limit=10)
print('Found', len(results), 'results')
for r in results[:5]:
    print(f"- {r.get('action_id', 'N/A')}: {r.get('display_name', 'N/A')}")