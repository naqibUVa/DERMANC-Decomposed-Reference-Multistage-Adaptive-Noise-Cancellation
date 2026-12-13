function imfs = decompose_emd(x, max_imf)
%DECOMPOSE_EMD  Empirical mode decomposition with the defaults of MATLAB's
%   emd(): spline envelopes through the extrema and both end samples,
%   Cauchy-type sift stop (0.2), <= max_imf IMFs, stop when the residual has
%   <= 1 extremum or the energy ratio exceeds 20 dB. IMFs are rows.
x = x(:)'; r = x; imfs = [];
for m = 1:max_imf
    [mx, mn] = extrema(r);
    if length(mx) + length(mn) <= 1, break; end
    if 10*log10(sum(x.^2) / max(sum(r.^2), 1e-300)) > 20, break; end
    h = r;
    for it = 1:100
        [mx, mn] = extrema(h);
        if length(mx) < 2 || length(mn) < 2, break; end
        hn = h - (envelope(mx, h) + envelope(mn, h)) / 2;
        sd = sum((h - hn).^2) / sum(h.^2);
        h = hn;
        if sd < 0.2, break; end
    end
    imfs = [imfs; h]; %#ok<AGROW>
    r = r - h;
end
end

function [mx, mn] = extrema(h)
d = diff(h);
mx = find(d(1:end-1) > 0 & d(2:end) <= 0) + 1;
mn = find(d(1:end-1) < 0 & d(2:end) >= 0) + 1;
end

function env = envelope(idx, h)
n = length(h);
xs = unique([1 idx n]);
if length(xs) < 4
    env = interp1(xs, h(xs), 1:n, 'linear');
else
    env = spline(xs, h(xs), 1:n);                % not-a-knot cubic spline
end
end
