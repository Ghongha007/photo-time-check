"""Reference sun positions from osint-visuals' shadow.py, for tests/sun.test.cjs.
python3 build/make_sun_reference.py path/to/osint-visuals/skills/shadow-diagram/scripts/shadow.py > tests/sun_reference.json"""
import importlib.util, json, random, sys
from datetime import datetime, timezone, timedelta
spec = importlib.util.spec_from_file_location("shadow", sys.argv[1])
sh = importlib.util.module_from_spec(spec); spec.loader.exec_module(sh)
random.seed(3); out = []
for _ in range(400):
    lat, lon = round(random.uniform(-70, 70), 4), round(random.uniform(-180, 180), 4)
    t = datetime(2000, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=random.randint(0, 40 * 365 * 86400))
    az, el = sh.sun_position(lat, lon, t)
    out.append([lat, lon, int(t.timestamp() * 1000), az, el])
print(json.dumps(out))
