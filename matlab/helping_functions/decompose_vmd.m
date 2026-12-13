function u = decompose_vmd(signal, alpha, tau, K, tol)
%DECOMPOSE_VMD  Variational mode decomposition (Dragomiretskiy & Zosso,
%   reference VMD.m with DC = 0, init = 1). Returns K modes as rows.
signal = signal(:)';
T0 = length(signal); h = floor(T0/2);
f = [signal(h:-1:1) signal signal(T0:-1:h+1)];          % mirror extension
T = length(f);
freqs = (1:T)/T - 0.5 - 1/T;
f_hat_plus = fftshift(fft(f));
f_hat_plus(1:T/2) = 0;
omega = 0.5/K * (0:K-1);
u_hat = zeros(K, T);
lambda = zeros(1, T);
pos = T/2+1:T;
sum_uk = zeros(1, T);
u_diff = tol + eps; n = 1; max_iter = 500;
while u_diff > tol && n < max_iter
    old = u_hat;
    sum_uk = old(K,:) + sum_uk - old(1,:);
    for k = 1:K
        if k > 1
            sum_uk = u_hat(k-1,:) + sum_uk - old(k,:);
        end
        u_hat(k,:) = (f_hat_plus - sum_uk - lambda/2) ./ (1 + alpha*(freqs - omega(k)).^2);
        p = abs(u_hat(k,pos)).^2;
        omega(k) = (freqs(pos) * p.') / sum(p);
    end
    lambda = lambda + tau*(sum(u_hat, 1) - f_hat_plus);
    n = n + 1;
    d = u_hat - old;
    u_diff = abs(eps + sum(sum(d.*d))/T);       % as in VMD.m: x*conj(x)'
end
full = zeros(K, T);
full(:, T/2+1:T) = u_hat(:, T/2+1:T);
full(:, T/2+1:-1:2) = conj(u_hat(:, T/2+1:T));
full(:, 1) = conj(full(:, end));
u = zeros(K, T);
for k = 1:K
    u(k,:) = real(ifft(ifftshift(full(k,:))));
end
u = u(:, T/4+1:3*T/4);
end
