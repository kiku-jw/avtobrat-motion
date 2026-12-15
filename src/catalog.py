from pathlib import Path
import json
def getfiles():
    path = Path(__file__).resolve().parents[1] / 'references/sources.json'
    return {uid: (path, value) for uid, value in json.loads(path.read_text())['foley'].items()}
