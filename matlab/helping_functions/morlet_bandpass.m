function y = morlet_bandpass(x, f_bpm)
%MORLET_BANDPASS  Band-pass x around f_bpm with the real part of a complex
%   Morlet wavelet, i.e. conv(real(cmorwavf(-4,4,N,1,f/60)), x, 'same').
x = x(:)';
n = length(x);
t = linspace(-4, 4, n);
psi = pi^-0.5 * cos(2*pi*f_bpm/60*t) .* exp(-t.^2);
full = conv(psi, x);
y = full(floor(n/2) + (1:n));
end
