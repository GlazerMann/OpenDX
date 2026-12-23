# Python bindings for DXLink

This optional companion controls the OpenDX executive through DXLink. Randall
Hopper released version 1.11 in 2001. See [ChangeLog](ChangeLog) and
[LICENSE](LICENSE) for provenance and attribution.

The Python 3 port uses the matching shared OpenDX installation from this
checkout. It retains `DX.DXL` and `DX.DXServer`. The original
[manual](docs/README) and programs in `test/` provide historical context.

See [installation](docs/INSTALL), [API notes](docs/API.md) and
[development](docs/DEVELOPMENT.md). The distribution is called `py-opendx`.
Import it as `DX`.

```python
from DX.DXServer import DXServer

with DXServer() as dx:
    dx.Send('Echo("Hello from Python");')
    dx.Sync()
```
