"""Copy only numeric quota data from T3 into the OBS source directory."""
from pathlib import Path
from datetime import datetime
import json, math, os

def timestamp(value):
    return int(datetime.fromisoformat(value.replace('Z','+00:00')).timestamp())

def read(provider):
    try:
        source = Path.home()/'.t3'/'caches'/(provider+'.json')
        data = json.loads(source.read_text())
        result = {'checked':timestamp(data['checkedAt'])}
        for window in data['usageLimits']['windows']:
            key = window.get('kind')
            if key not in ('session','weekly'): continue
            percent = window.get('usedPercent')
            if type(percent) in (int,float) and math.isfinite(percent) and 0 <= percent <= 100:
                result[key] = [round(percent,1),timestamp(window['resetsAt'])]
        return result
    except (OSError,ValueError,KeyError,TypeError,AttributeError,OverflowError):
        return {}

if __name__ == '__main__':
    payload = [read(p) for p in ('claudeAgent','codex')]
    target = Path(__file__).with_name('usage.js')
    temp = target.with_suffix('.tmp')
    temp.write_text('window.usage = '+json.dumps(payload)+';\n')
    os.replace(temp,target)
