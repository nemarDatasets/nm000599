[![DOI](https://img.shields.io/badge/DOI-10.82901%2Fnemar.nm000599-blue)](https://doi.org/10.82901/nemar.nm000599)

# Micro-ECoG, unlabeled 2s windows

This BIDS derivative contains 2 human micro-ECoG recordings from 2 participants. Each BrainVision recording concatenates the participant’s windows in release order. Window boundaries represent discontinuities. The source gives no timestamps or condition labels from which to reconstruct a continuous experiment.

## Source

Nicholas Rogers (2019), *Micro-ECoG, unlabeled 2s windows*, Figshare version 4, https://doi.org/10.6084/m9.figshare.7633418.v4 (DOI 10.6084/m9.figshare.7633418.v4). The data are licensed under CC BY 4.0 (CC-BY-4.0). See LICENSE.

Both human MATLAB arrays were converted. The two mouse recordings were excluded because this dataset covers humans only. The original MATLAB files and source notes are available from Figshare and are absent from the current tree. The conversion omits grid maps, plotting order and undocumented trigger information.

## Recordings and events

The paper describes an Intan RHD2000 system sampled at 20000 Hz, with larger nearby electrodes as references and a scalp ground. Acquisition used a built-in 0.1 Hz high-pass and 7500 Hz low-pass filter. The source notes describe downsampling to 4000 Hz and division into nominal 2 s windows. Each window has 8001 samples, or 2.00025 s of stored signal. The two recordings contain 527 windows with 37 channels and 326 windows with 44 channels, respectively. Together they contain 853 windows and 0.47395 hours of signal.

The task label `unstructured` follows the source notes. Each `epoch` event marks one window in release order. The source does not label task or anesthesia changes by window. The BrainVision signals are float32 casts of the deposited values. Physical units are undocumented. Channel tables retain the reference channel numbers and Intan metadata. Electrode coordinates are unavailable.

## Ethics

Rogers et al. (2019), [Methods, Ethics statement](https://doi.org/10.1371/journal.pcbi.1006769)

> All human subject research was conducted in accordance with a study protocol that was reviewed and approved by the UC San Diego Health Institutional Review Board (protocol #121090).

## Conversion

The conversion script and numerical checks are in `code/`. See `code/README.md` for the input requirements. The two BrainVision triplets are accompanied by iEEG sidecars, channel tables, electrode tables and events.

## Directory layout

The root contains participant tables and dataset metadata. Each `sub-*/ieeg/` directory contains one BrainVision triplet and accompanying sidecars. Quality reports are under `derivatives/neuralreport/`.
