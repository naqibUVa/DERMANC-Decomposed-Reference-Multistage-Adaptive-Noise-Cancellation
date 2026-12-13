function [fout, TR, peak1] = tracking_and_verification(i, e3, noises, denn, lastf, TR, pk1)
%TRACKING_AND_VERIFICATION  Choose the HR of window i from 3 candidate peaks.
%   1. Peak-priority resolution (paper Algorithm 1, delta_f = 2 BPM): a peak
%      within 2 BPM of a motion-artifact frequency loses priority.
%   2. Verification against the previous HR (Delta1 = 15 BPM, 25 BPM when
%      the energy rises sharply; Delta2 = 7 BPM).
%   3. Trend tracking (beta = 0.8) and the three-consecutive-peaks rule.
%   lastf : HR of previous windows, TR : trend values, pk1 : first-priority
%   peaks of previous windows, denn = energy(i)/energy(i-3) (0 at start).
near = @(f) any(abs(f - noises) < 2);
inb  = @(f) f > 60 && f < 210;
if i > 1, lf = lastf(i-1); else, lf = NaN; end
if length(TR) < i, TR(i) = 0; end

% --- 1. peak priority (Algorithm 1) ---------------------------------------
if near(e3(1)) && inb(e3(1))
    if near(e3(2)) && inb(e3(2))
        if near(e3(3)) && inb(e3(3))
            e3 = [0 e3(1) e3(2)];
        else
            e3 = [e3(3) e3(1) e3(2)];
        end
    else
        e3([1 2]) = e3([2 1]);
    end
end
if i > 3 && denn > 2
    for k = 1:3
        if near(e3(k)), e3(k) = 0; end
    end
end

% --- initial choice --------------------------------------------------------
if denn < 2
    cand = e3(e3 > 60 & e3 < 210);
    if isempty(cand), fout = lf; else, fout = cand(1); end
elseif inb(e3(1)) && e3(1) > lf
    fout = e3(1);
elseif inb(e3(2)) && e3(2) > lf
    fout = e3(2);
else
    [~, k] = min(abs(e3 - lf));
    if k == 1 && abs(e3(1) - lf) < 10, fout = e3(1); else, fout = lf; end
end
peak1 = e3(1);

if i > 1
    % --- 2. verification ----------------------------------------------------
    k = 0;
    if denn < 20
        [~, k] = min(abs(e3 - lf));
        fout = e3(k);
    end
    if denn > 2, tol1 = 25; else, tol1 = 15; end
    prop = 0;
    if abs(fout - lf) > tol1 || fout < 60 || fout > 200
        fout = lf;
    elseif k == 1
        prop = 1;
    elseif abs(abs(e3(1) - lf) - abs(fout - lf)) < 5
        fout = e3(1);
    elseif abs(fout - lf) < 7
        prop = 2;
    elseif abs(fout - lf) > 7 && abs(e3(1) - lf) < tol1
        fout = e3(1); prop = 1;
    elseif abs(fout - lf) > 7 && abs(e3(1) - lf) > tol1
        fout = lf;
    end

    % --- 3. trend tracking --------------------------------------------------
    if i > 2
        TR(i) = 0.8*(fout - lf) + 0.2*(TR(i-1) - TR(i-2));
    else
        TR(i) = 0;
    end
    if denn < 20
        d = abs(fout - lf);
        if TR(i-1) == 0
            if d > 10, fout = lf + 5*sign(fout - lf); end
        elseif d > abs(2*TR(i-1)) && d > 5
            fout = lf + TR(i);
        elseif ~(d < abs(2*TR(i-1)) || d < 5)
            fout = lf;
        end
    end

    % three consecutive, consistent first peaks -> follow them
    if fout ~= e3(1) && i > 3 && prop ~= 1
        pkk = [pk1(i-2:i-1) peak1];
        dp = abs(diff(pkk));
        if all(pkk ~= 0) && std(dp) < 3 && mean(dp) < 5 ...
                && e3(1) > 0.7*lf && e3(1) < 1.9*lf
            fout = e3(1);
            TR(1:i) = 0;
        end
    end
else
    TR(1:i) = 0;
end
end
