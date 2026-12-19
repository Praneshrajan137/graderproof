.PHONY: verify
verify:
	/usr/bin/env -i PATH=/usr/bin:/bin /usr/local/bin/python3 -I -m pytest --rootdir=/tests -o addopts="" --noconftest -p no:cacheprovider -q /tests/test_state.py
