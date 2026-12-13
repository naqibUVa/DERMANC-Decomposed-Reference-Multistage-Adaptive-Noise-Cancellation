function [pxx, f] = welch_psd(x, win_len, noverlap, nfft, fs)
%WELCH_PSD  One-sided Welch PSD, symmetric Hamming window
%   (identical to pwelch(x, win_len, noverlap, nfft, fs), no toolbox needed).
x = x(:)';
n = 0:win_len-1;
w = 0.54 - 0.46*cos(2*pi*n/(win_len-1));
step = win_len - noverlap;
n_seg = floor((length(x) - noverlap) / step);
acc = zeros(1, nfft);
for s = 0:n_seg-1
    seg = x(s*step + (1:win_len)) .* w;
    acc = acc + abs(fft(seg, nfft)).^2;
end
pxx = acc / n_seg / (fs * sum(w.^2));
pxx = pxx(1:nfft/2+1);
pxx(2:nfft/2) = 2*pxx(2:nfft/2);
f = (0:nfft/2) * fs / nfft;
end
