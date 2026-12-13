function [P, Q, X, Y, Z, N] = extract_frame(sig, i, factor)
%EXTRACT_FRAME  Window i (1-based, 8 s, 2-s shift) down-sampled by factor.
%   PPG and accelerometer channels are mean-removed and max-normalised;
%   N is the mean-removed sum of the three (un-normalised) acc. axes.
WIN = 1000; STEP = 250;
idx = (i-1)*STEP + (1:factor:WIN);
rows = sig(end-4:end, idx);
nrm = @(v) (v - mean(v)) / max(v - mean(v));
P = nrm(rows(1,:)); Q = nrm(rows(2,:));
X = nrm(rows(3,:)); Y = nrm(rows(4,:)); Z = nrm(rows(5,:));
N = rows(3,:) + rows(4,:) + rows(5,:);
N = N - mean(N);
end
