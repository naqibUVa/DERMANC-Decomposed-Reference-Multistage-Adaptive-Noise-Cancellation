function [per, summary] = compute_metrics(est_list, true_list)
%COMPUTE_METRICS  Paper metrics. per: [AAE AAEP SD] per recording (rows).
%   summary: mean AAE/AAEP, Pearson r over all windows, LOA = mu +/- 1.96
%   sigma (mu: mean difference over all windows, sigma: mean per-recording
%   SD, as in the original script).
n = numel(est_list); per = zeros(n, 3);
all_est = []; all_true = [];
for k = 1:n
    err = est_list{k} - true_list{k};
    per(k,:) = [mean(abs(err)) mean(abs(err)./true_list{k})*100 std(err)];
    all_est = [all_est est_list{k}]; all_true = [all_true true_list{k}]; %#ok<AGROW>
end
mu = mean(all_true - all_est);
sd = mean(per(:,3));
c = corrcoef(all_est, all_true);
summary = struct('AAE', mean(per(:,1)), 'AAEP', mean(per(:,2)), ...
                 'PCC', c(1,2), 'LOA', [mu - 1.96*sd, mu + 1.96*sd]);
end
