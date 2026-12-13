%MAIN  DERMANC -- heart-rate estimation from wrist PPG (IEEE Access 2022).
%
%   Runs the method on the 12 training recordings in ../Dataset and reports
%   the paper's metrics (AAE, AAEP, LOA, PCC). Works in MATLAB (no toolbox
%   required) and GNU Octave.
%
%   Set CASES below:
%     'vmd'   V-DERMANC, adaptive soft/moderate/hard LMS     (Table 2, Case IV)
%     'emd'   E-DERMANC                                       (Table 2, Case III)
%     'manc'  raw X, Y, Z accelerometer channels as references(Table 2, Case II)
%     'anc'   mean of the 3 accelerometer channels            (Table 2, Case I)
%     'soft' / 'moderate' / 'hard'  V-DERMANC with one forced LMS level (Fig. 11)
%
%   Results (git-ignored) go to ../results/matlab/<case>_*.csv|png.

here = fileparts(mfilename('fullpath'));
if isempty(here), here = pwd; end
addpath(fullfile(here, 'helping_functions'));
dataset_dir = fullfile(here, '..', 'Dataset');
out_dir = fullfile(here, '..', 'results', 'matlab');
if ~exist(out_dir, 'dir'), mkdir(out_dir); end

if ~exist('CASES', 'var')    % set CASES before calling main to run other cases
    CASES = {'vmd'};          % e.g. {'vmd','emd','manc','anc','soft','moderate','hard'}
end
MAKE_PLOTS = true;

% ---------------------------------------------------------------- settings
base = struct('factor', 5, ...      % 125 Hz -> 25 Hz
              'nfft', 4096, ...     % FFT length of the periodograms
              'energy_thr', 10, ... % frame selection: sum(diff(x+y+z).^2) > thr
              'vmd_K', 3, 'vmd_alpha', 500, 'vmd_tau', 0.5, 'vmd_tol', 1, ...
              'emd_max_imf', 4, 'method', 'vmd', 'level', 'adaptive');

for c = 1:numel(CASES)
    name = CASES{c};
    cfg = base;
    switch name
        case {'vmd', 'emd', 'manc', 'anc'}, cfg.method = name;
        case {'soft', 'moderate', 'hard'},  cfg.method = 'vmd'; cfg.level = name;
        otherwise, error('unknown case %s', name);
    end
    est_list = cell(1, 12); true_list = cell(1, 12); t_win = zeros(1, 12);
    for k = 1:12
        [sig, bpm] = load_recording(dataset_dir, k);
        n_win = length(bpm);
        est = zeros(1, n_win); energy = zeros(1, n_win);
        TR = 0; pk1 = zeros(1, n_win);
        tic;
        for i = 1:n_win
            if i > 1, last_hr = est(i-1); else, last_hr = 0; end
            [e3, noises, energy(i)] = process_frame(sig, i, last_hr, cfg);
            noises = sort(noises); noises = noises(noises >= 60);
            if i > 3, denn = energy(i)/energy(i-3); else, denn = 0; end
            [est(i), TR, pk1(i)] = tracking_and_verification(i, e3, noises, denn, est, TR, pk1);
        end
        t_win(k) = toc / n_win;
        est_list{k} = est; true_list{k} = bpm;
        fprintf('%s  subject %2d  AAE %.2f\n', name, k, mean(abs(est - bpm)));
    end
    [per, s] = compute_metrics(est_list, true_list);
    fprintf('%-9s AAE %.2f  AAEP %.2f  LOA [%.2f, %.2f]  PCC %.4f  (%.0f ms/window)\n', ...
            name, s.AAE, s.AAEP, s.LOA(1), s.LOA(2), s.PCC, 1000*mean(t_win));

    fid = fopen(fullfile(out_dir, [name '_per_subject.csv']), 'w');
    fprintf(fid, 'subject,AAE,AAEP,SD\n');
    fprintf(fid, '%d,%.4f,%.4f,%.4f\n', [(1:12)' per]');
    fclose(fid);
    fid = fopen(fullfile(out_dir, [name '_estimates.csv']), 'w');
    fprintf(fid, 'subject,window,true_bpm,est_bpm\n');
    for k = 1:12
        n_win = length(true_list{k});
        fprintf(fid, '%d,%d,%.4f,%.4f\n', [k*ones(1, n_win); 1:n_win; true_list{k}; est_list{k}]);
    end
    fclose(fid);
    fid = fopen(fullfile(out_dir, [name '_summary.csv']), 'w');
    fprintf(fid, 'AAE,AAEP,LOA_low,LOA_high,PCC,ms_per_window\n%.4f,%.4f,%.4f,%.4f,%.5f,%.2f\n', ...
            s.AAE, s.AAEP, s.LOA(1), s.LOA(2), s.PCC, 1000*mean(t_win));
    fclose(fid);
    if MAKE_PLOTS
        plot_results([est_list{:}], [true_list{:}], s.LOA, name, ...
                     fullfile(out_dir, [name '_pearson_bland_altman.png']));
    end
end
