function e = lms_filter(ref, d, M, mu)
%LMS_FILTER  LMS adaptive noise canceller (same as dsp.LMSFilter /
%   adaptfilt.lms): M taps, step mu, zero initial weights. Returns the
%   error e = d - y, i.e. the noise-cancelled signal.
ref = ref(:)'; d = d(:)';
w = zeros(1, M);
buf = [zeros(1, M-1) ref];
e = zeros(1, length(d));
for k = 1:length(d)
    u = buf(k+M-1:-1:k);
    e(k) = d(k) - w*u.';
    w = w + mu*e(k)*u;
end
end
