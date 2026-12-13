function pk = find_local_peaks(y, min_height, min_distance, npeaks)
%FIND_LOCAL_PEAKS  findpeaks(y,'MinPeakHeight',h,'MinPeakDistance',d,
%   'SortStr','descend','NPeaks',n) without the Signal Processing Toolbox.
%   Returns 1-based peak indices, highest first.
y = y(:)';
yt = [NaN y NaN];
keep = 1;
for k = 2:length(yt)
    if ~(yt(k) == yt(k-1) || (isnan(yt(k)) && isnan(yt(k-1))))
        keep(end+1) = k; %#ok<AGROW>
    end
end
s = sign(diff(yt(keep)));
imax = 1 + find(diff(s) < 0);
pk = keep(imax) - 1;
pk = pk(y(pk) > min_height);
[~, o] = sort(-y(pk));                      % stable, highest first
order = pk(o);
dead = false(size(order));
for k = 1:length(order)
    if ~dead(k)
        dead = dead | abs(order - order(k)) <= min_distance;
        dead(k) = false;
    end
end
pk = sort(order(~dead));
[~, o] = sort(-y(pk));
pk = pk(o);
pk = pk(1:min(npeaks, length(pk)));
end
