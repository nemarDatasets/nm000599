"""Convert the human Rogers et al. (2019) Figshare MAT files to BIDS iEEG.

Usage: python convert_rogers2019_bids.py <PATH_TO_DATA> <PATH_TO_OUTPUT>
The input directory must contain S1_data.mat and S2_data.mat.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import scipy.io as sio

from b3w3_common import add_electrodes_na, write_vhdr, wjson, wtsv

NAME = "Micro-ECoG, unlabeled 2s windows"
COLS = ["name", "type", "units", "low_cutoff", "high_cutoff", "sampling_frequency", "reference", "group", "status", "status_description", "description"]


def write_run(directory, stem, data, sampling_frequency, names):
    data = np.asarray(data, dtype=np.float64)
    data.astype("<f4", copy=False).tofile(directory / f"{stem}.eeg")
    write_vhdr(str(directory / stem), data.shape[1], sampling_frequency, names, ["n/a"] * data.shape[1], fmt="IEEE_FLOAT_32", comment="Rogers et al. (2019) Figshare release converted to BIDS")


def convert(source_dir, output_dir):
    source_dir = Path(source_dir)
    output_dir = Path(output_dir)
    reports = []
    for subject in ("S1", "S2"):
        source = source_dir / f"{subject}_data.mat"
        release = sio.loadmat(source, squeeze_me=True, struct_as_record=False)[subject]
        info = np.atleast_1d(release.info)
        names = [str(item.custom_channel_name).replace("-", "") for item in info]
        native_names = [str(item.native_channel_name) for item in info]
        sampling_frequency = float(release.fsds)
        epochs = [np.asarray(epoch, dtype=np.float64) for epoch in np.atleast_1d(release.epoch)]
        channel_count = len(names)
        assert all(epoch.shape == (channel_count, epochs[0].shape[1]) for epoch in epochs)
        data = np.concatenate([epoch.T for epoch in epochs], axis=0)
        bids_subject = f"sub-{subject}"
        directory = output_dir / bids_subject / "ieeg"
        directory.mkdir(parents=True, exist_ok=True)
        stem = f"{bids_subject}_task-unstructured_ieeg"
        write_run(directory, stem, data, sampling_frequency, names)
        points_per_epoch = epochs[0].shape[1]
        events = [[round(i * points_per_epoch / sampling_frequency, 6), round(points_per_epoch / sampling_frequency, 6), "epoch", i + 1, i * points_per_epoch] for i in range(len(epochs))]
        wtsv(directory / f"{bids_subject}_task-unstructured_events.tsv", ["onset", "duration", "trial_type", "epoch_index", "sample"], events)
        refs = [int(item) for item in np.atleast_1d(release.refs)]
        rows = []
        for name, native, item in zip(names, native_names, info):
            impedance = np.atleast_1d(item.electrode_impedance_magnitude)
            value = impedance.flat[0] if impedance.size else "n/a"
            rows.append([name, "ECOG", "n/a", "n/a", "n/a", sampling_frequency, "Nearby larger electrodes (release field refs: " + ",".join(map(str, refs)) + ")", "grid", "good", "n/a", f"Intan native channel {native}, port {item.port_name}; release impedance magnitude {value} (0 = not measured)"])
        wtsv(directory / f"{bids_subject}_task-unstructured_channels.tsv", COLS, rows)
        duration = data.shape[0] / sampling_frequency
        wjson(directory / f"{stem}.json", {"TaskName": "unstructured", "TaskDescription": "Unlabelled 2.0 s windows; the release describes experimental tasks and/or changes in anaesthesia but provides no window labels.", "SamplingFrequency": sampling_frequency, "PowerLineFrequency": 60, "SoftwareFilters": {"Downsampling": {"Description": "20 kHz to 4 kHz by the authors; otherwise unfiltered LFP (release info.txt)"}}, "iEEGReference": "Larger electrodes within a few centimeters of the grid (release field refs lists channel numbers " + ",".join(map(str, refs)) + ")", "iEEGGround": "Scalp", "Manufacturer": "Intan Technologies", "ManufacturersModelName": "RHD2000", "iEEGPlacementScheme": "submillimetre micro-ECoG grid on or near the superior temporal gyrus, 0.4 mm contact spacing (release info.txt)", "ECOGChannelCount": channel_count, "SEEGChannelCount": 0, "RecordingType": "epoched", "EpochLength": round(points_per_epoch / sampling_frequency, 6), "RecordingDuration": round(duration, 6)})
        reports.append({"subject": subject, "stem": stem, "n_epochs": len(epochs), "n_channels": channel_count, "n_samples": int(data.shape[0]), "dur_s": duration})
    add_electrodes_na(output_dir, "No contact coordinates in the release (x, y, z = n/a); names are the release channel names.", spatial_ref="none: the release has no electrode coordinates")
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_dir", metavar="<PATH_TO_DATA>")
    parser.add_argument("output_dir", metavar="<PATH_TO_OUTPUT>")
    args = parser.parse_args()
    reports = convert(args.source_dir, args.output_dir)
    code_dir = Path(args.output_dir) / "code"
    code_dir.mkdir(parents=True, exist_ok=True)
    (code_dir / "conversion_report.json").write_text(json.dumps(reports, indent=2) + "\n")
    print(json.dumps({"name": NAME, "runs": len(reports), "subjects": [r["subject"] for r in reports]}))


if __name__ == "__main__":
    main()
