function [sig, bpm] = load_recording(dataset_dir, k)
%LOAD_RECORDING  Training recording k (1..12) of the IEEE SPC 2015 dataset.
%   sig : 6 x N (ECG, PPG1, PPG2, accX, accY, accZ) at 125 Hz
%   bpm : ground-truth HR of every 8-s window (2-s shift)
if k == 1, typ = 1; else, typ = 2; end
name = sprintf('DATA_%02d_TYPE%02d', k, typ);
S = load(fullfile(dataset_dir, [name '.mat']));
B = load(fullfile(dataset_dir, [name '_BPMtrace.mat']));
sig = double(S.sig);
bpm = double(B.BPM0(:)');
end
