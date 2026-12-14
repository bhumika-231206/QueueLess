# Baseline design

Empirical global mean/median and hour-of-day and exact-queue historical summaries fit from training restricted targets only. Sparse and unseen groups fall back to the training global mean; native and fallback predictions are reported separately. Without a real-time history availability contract, historical-arrival/service rates are unsupported. They are not estimated from complete simulation runs.

The workload point heuristic is `(queue + busy/2)/(active*mu)` in minutes and may be clipped to a requested horizon. Clipping an unrestricted point estimate is not `E[min(W,tau)]`; it is labeled a clipped point prediction.

For M/M/c, rates use arrivals/minute and service completions/counter/minute. With `a=lambda/mu`, `rho=lambda/(c*mu)<1`, Erlang C gives wait probability `p`. Let `r=c*mu-lambda`. Unrestricted `E[Wq]=p/r`; restricted `E[min(Wq,tau)]=p*(1-exp(-r*tau))/r`; `P(Wq<=tau)=1-p*exp(-r*tau)`. `expm1` and log-sum-exp terms stabilize calculation. M/M/1 is c=1. Zero arrivals imply zero wait; zero counters, missing/invalid parameters, unsupported stationarity, or rho>=1 return an unavailable reason. No finite steady-state estimate is emitted when unstable.

The workload heuristic requires observed queue, busy and active counts and a training estimated service rate. Its busy/2 residual approximation is a rough exponential-service assumption, not a calibrated restricted expectation. Finite-horizon bursts, outages, startup and closing violate stationary assumptions. Simulator truth is never used.
