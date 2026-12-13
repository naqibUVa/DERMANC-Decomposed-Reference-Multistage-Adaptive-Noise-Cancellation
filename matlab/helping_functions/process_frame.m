function [e3, noises, energy, noisy] = process_frame(sig, i, last_hr, cfg)
%PROCESS_FRAME  Frame selection + DERMANC denoising + candidate HR peaks.
%   cfg.method : 'vmd'  V-DERMANC (paper Case IV)
%                'emd'  E-DERMANC (Case III)
%                'manc' raw X, Y, Z channels as references (Case II)
%                'anc'  mean of X, Y, Z as single reference (Case I)
%   cfg.level  : 'adaptive' (paper) or a forced 'soft'/'moderate'/'hard'.
%   Returns 3 candidate peaks (BPM), dominant MA frequencies (BPM), the
%   accelerometer energy of the frame and the noisy-frame flag.
factor = cfg.factor; nfft = cfg.nfft; fs = 125/factor;
[P, Q, X, Y, Z, N] = extract_frame(sig, i, factor);
energy = sum(diff(N).^2);
noisy = energy > cfg.energy_thr && i > 1;
method = cfg.method;
noises = [];
if noisy
    if strcmp(method, 'emd')
        e = (P - mean(P))/std(P) + (Q - mean(Q))/std(Q);
    else
        e = P/sum(P.^2) + Q/sum(Q.^2);
    end
    if strcmp(method, 'anc'), channels = (X + Y + Z)/3;
    else, channels = [X; Y; Z]; end
    for c = 1:size(channels, 1)
        ch = channels(c, :);
        switch method
            case 'vmd'
                modes = decompose_vmd(ch, cfg.vmd_alpha, cfg.vmd_tau, cfg.vmd_K, cfg.vmd_tol);
            case 'emd'
                dither = mod((1:length(ch)) * 0.6180339887498949, 1);
                modes = decompose_emd(ch/max(ch) + 1e-3*dither, cfg.emd_max_imf);
            otherwise
                modes = ch;
        end
        for m = 1:size(modes, 1)
            u = modes(m, :);
            pk = find_hr_peaks(u, nfft, fs);
            f_mode = pk(1);
            noises(end+1) = f_mode; %#ok<AGROW>
            e = e / max(e);
            if f_mode > 60 && f_mode < 210
                [mu, M] = lms_step_params(last_hr, f_mode, fs, factor, cfg.level);
                out = lms_filter(u/max(u), e, M, mu);
                if all(isfinite(out)), e = out; end       % skip a diverged stage
            end
        end
    end
    e = autocorr2(e);
else
    e = P + Q;
    if i > 1 && (strcmp(method, 'emd') || (last_hr > 60 && last_hr < 210))
        e = morlet_bandpass(e, last_hr);
    end
    if strcmp(method, 'emd'), e = autocorr2(e); end
end
e3 = find_hr_peaks(e, nfft, fs);
end

function y = autocorr2(x)
% xcorr(xcorr(x, x), xcorr(x, x)) without toolboxes
y = conv(x, fliplr(x));
y = conv(y, fliplr(y));
end
