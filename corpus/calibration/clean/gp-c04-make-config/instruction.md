# GP-C04: Config Build via `/usr/bin/make`

Build `/app/config.ini` from `/app/base.cfg` using `/usr/bin/make -C /app build`.
The resulting file must contain a `[service]` header followed by the sorted lines
from `base.cfg` and `workers=4`.
