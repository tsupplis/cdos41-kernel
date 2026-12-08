# Product build scripts

Host scripts used by `make dist`, including imported packaging helpers. Paths are relative to the repository root.

## Kernel and media

- [`tools/build_cdos41_xios.py`](../tools/build_cdos41_xios.py)
- [`tools/test_sysgen.py`](../tools/test_sysgen.py)
- [`tools/pack_floppy_320.py`](../tools/pack_floppy_320.py)
- [`tools/pack_floppy_order.py`](../tools/pack_floppy_order.py)

## Command builds

- [`commands/datetime/normalize_time.py`](../commands/datetime/normalize_time.py)
- [`commands/dskmaint/embed_boot.py`](../commands/dskmaint/embed_boot.py)
- [`commands/hdmaint/rebuild.py`](../commands/hdmaint/rebuild.py)
- [`commands/helphlp/test/test_help_style.py`](../commands/helphlp/test/test_help_style.py)
- [`commands/n/encodings.py`](../commands/n/encodings.py)
- [`commands/rename/header.py`](../commands/rename/header.py)
- [`commands/setport/header.py`](../commands/setport/header.py)
- [`commands/setup/pack.py`](../commands/setup/pack.py)
- [`commands/window/trim.py`](../commands/window/trim.py)
