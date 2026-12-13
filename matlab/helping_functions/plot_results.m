function plot_results(est, truth, loa, ttl, path)
%PLOT_RESULTS  Pearson scatter and Bland-Altman plot (paper Fig. 10).
c = corrcoef(est, truth); d = truth - est; avg = (truth + est)/2;
fig = figure('Visible', 'off', 'Position', [100 100 1100 450]);
subplot(1,2,1); plot(truth, est, 'r.', 'MarkerSize', 6); hold on;
plot([60 200], [60 200], 'Color', [.5 .5 .5]);
xlabel('Ground-truth HR (BPM)'); ylabel('Estimated HR (BPM)');
title(sprintf('Pearson correlation: %.4f', c(1,2)));
subplot(1,2,2); plot(avg, d, 'r.', 'MarkerSize', 6); hold on;
xl = [min(avg) max(avg)];
plot(xl, [1 1]*mean(d), 'k-', xl, [1 1]*loa(1), 'k:', xl, [1 1]*loa(2), 'k:');
xlabel('Average of ground truth and estimate (BPM)'); ylabel('Difference (BPM)');
title(sprintf('LOA [%.2f, %.2f]  %s', loa(1), loa(2), ttl));
print(fig, path, '-dpng', '-r120');
close(fig);
end
