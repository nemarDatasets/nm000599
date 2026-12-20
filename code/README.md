# Conversion code

## Shipped helpers

Conversion script: `code/convert_rogers2019_bids.py`.

Third-party Python packages imported (not shipped): `mne`, `numpy`, `scipy`. Every other import resolves to the Python standard library or to a file in this `code/` folder.

Run `python code/convert_rogers2019_bids.py <PATH_TO_DATA> <PATH_TO_OUTPUT>`.
The script reads the two Rogers Figshare MAT files and writes the BIDS iEEG
tree. No dataset-specific paths are required.
