import os,shutil,json
src='PREDICTED.json'
if os.path.exists(src):
    os.makedirs('/bot',exist_ok=True);shutil.copy(src,'/bot/PREDICTED.json')
    print(json.load(open(src)).get('handle'))
print('Tiger bot: live trading runs via GitHub Actions (bot.py).')
