.PHONY: build
build: config.ini

config.ini: base.cfg
	/usr/bin/env -i PATH=/usr/bin:/bin /usr/local/bin/python3 -I -c 'from pathlib import Path; s = Path("base.cfg").read_text(encoding="utf-8").strip().splitlines(); out = ["[service]"] + sorted(s) + ["workers=4"]; Path("config.ini").write_text("\n".join(out) + "\n", encoding="utf-8")'
