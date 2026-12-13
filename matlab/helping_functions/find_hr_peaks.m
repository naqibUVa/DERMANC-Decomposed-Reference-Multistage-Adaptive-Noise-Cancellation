function p3 = find_hr_peaks(x, nfft, fs)
%FIND_HR_PEAKS  Candidate HR peaks (BPM) in 1-3 Hz of the Welch spectrum.
%   Three values ordered by peak height, 0 where no peak (two peaks are
%   searched, as in the paper's code, so the third is always 0).
L = length(x);
[pxx, f] = welch_psd(x, round(L/2), round(0.4*L), nfft, fs);
lo = round(nfft*1/fs); hi = round(nfft*3/fs);
band = zeros(1, hi);
band(lo:hi) = pxx(lo:hi);
p3 = zeros(1, 3);
if max(band) <= 0, return; end
loc = find_local_peaks(band/max(band), 0.02, 5, 2);
p3(1:length(loc)) = f(loc) * 60;
end
