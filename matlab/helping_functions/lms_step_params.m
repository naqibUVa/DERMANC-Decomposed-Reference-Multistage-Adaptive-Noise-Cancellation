function [mu, M] = lms_step_params(last_hr, f_noise, fs, factor, level)
%LMS_STEP_PARAMS  Step size and filter length of one LMS stage.
%   gap = |previous HR - dominant frequency of the reference mode| (BPM)
%     soft      gap <  5 BPM : mu = factor^2*1.6e-5           , M = fs
%     moderate  gap < 30 BPM : mu = 0.25*gap*factor^2*1.6e-5  , M = fs
%     hard      otherwise    : mu = 7.5*factor^2*1.6e-5       , M = 2 fs
%   level = 'soft' | 'moderate' | 'hard' forces one level for every stage
%   (paper Fig. 11); a forced moderate level uses mu = 0.0012 (gap = 12).
if nargin < 5, level = 'adaptive'; end
base = factor^2 * 1.6e-5;
M = floor(fs);
gap = abs(last_hr - f_noise);
if strcmp(level, 'adaptive')
    if gap < 5, level = 'soft';
    elseif gap < 30, level = 'moderate';
    else, level = 'hard'; end
elseif strcmp(level, 'moderate')
    gap = 12;
end
switch level
    case 'soft',     mu = base;
    case 'moderate', mu = 0.25*gap*base;
    otherwise,       mu = 7.5*base; M = 2*M;
end
end
