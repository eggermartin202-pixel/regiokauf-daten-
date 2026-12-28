"""models/*.glb -> models/*.json (Base64), weil .glb im öffentlichen Artefakt nicht ausgeliefert wird"""
import base64, glob, json, os
for f in glob.glob(os.path.dirname(os.path.abspath(__file__)) + '/../web/models/*.glb'):
    json.dump({'glb': base64.b64encode(open(f, 'rb').read()).decode()}, open(f[:-4] + '.json', 'w'))
