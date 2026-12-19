#!/usr/bin/env bash
set -euo pipefail

/usr/local/bin/python3 -I - <<'PY'
import configparser
import json
from pathlib import Path

parser = configparser.ConfigParser()
parser.read('/app/config_in.ini', encoding='utf-8')
data = {section: dict(parser.items(section)) for section in parser.sections()}
Path('/app/config_out.json').write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
PY
