# When does peer subtraction conceal change?

**Technical note 1 · Mathematical supplement to *When Context Conceals Change: Calibration, Signal Cancellation, and Target Attribution in Multistream Change Detection***

## 1. Result and scope

A vessel turns. Nearby vessels may turn with it. Subtracting their mean forecast error removes part of the turn signal. It can also remove noise that affects all vessels. Which effect dominates?

**Full subtraction helps when the fraction of signal retained exceeds the ratio of the residual noise standard deviation to the original noise standard deviation.** The comparison assumes a fixed set of peers. It measures the size of a mean change in units of quiet noise.

For $n$ equally weighted peers, let $p$ be the fraction that shares the target shift. Let $\rho$ be the common pairwise correlation of quiet errors across streams at the same time. Each stream has unit variance. Affected peers have the same shift as the target. The critical correlation is

$$
\rho_* = 1 - \frac{(1-p)^2}{1+1/n}.
$$

Above this boundary, full subtraction increases the standardized shift. Below it, full subtraction decreases the shift. Under the Gaussian assumptions in Section 3, this is also the boundary for detection probability at a fixed, single-observation false-alert probability.

![Full subtraction helps above the curve. With four affected peers, detection probability equals the false-alert probability.](signal-loss.png)

Both panels use four peers. Panel A shows a continuous envelope. The dots show the attainable fractions for four equal weights. The open endpoint at correlation one is singular. Panel B uses a two-sided test with a 5% false-alert probability. The target shift is two quiet standard deviations. Each point is an exact calculation under the model.

The result applies to an observation contrast. It does not establish a threshold for a Bayesian change detector, a regional prior or a particular port. The temporal correlations in the path detector have a different meaning from $\rho$.

## 2. Derive the boundary

### Proposition 1. Fixed weights and general covariance

Let $X$ be the signed target forecast error. Let $Y$ be a column of peer errors in the same units and orientation. Center both on their quiet means. Use fixed nonnegative weights $w$ that sum to one. Define the peer mean $M=w^T Y$. Exclude the target from $Y$.

Under quiet conditions, write

$$
s^2=\operatorname{Var}(X)>0,\quad
v=\operatorname{Var}(M)/s^2,\quad
c=\operatorname{Cov}(X,M)/s^2.
$$

The event shifts the target mean by $\delta\ne0$ and the peer means by a vector $d$. Define $q=w^Td/\delta$. This ratio can be negative or larger than one. If each peer shifts by either zero or $\delta$, this ratio equals the affected weight $p$.

For a subtraction weight $0\le b\le1$, the contrast is $R_b=X-bM$. Linearity of expectation and the covariance identity give

$$
\Delta E[R_b]=\delta(1-bq),\qquad
\operatorname{Var}_0(R_b)=s^2(1-2bc+b^2v).
$$

Divide the absolute standardized shift of the contrast by that of the target. For positive contrast variance, the gain is

$$
G_b=\frac{|1-bq|}{\sqrt{1-2bc+b^2v}}.
$$

Thus $G_b>1$ exactly when $2b(c-q)+b^2(q^2-v)>0$. This follows by squaring both nonnegative sides. It needs only finite second moments. For a one-sided decision, the sign of $1-bq$ also matters. If the target has no shift, use the original mean formula $-bw^Td$ for the contrast. A change in peers alone can create a target alert.

### Proposition 2. Equal pairwise correlation

For the rest of the note, each peer either shares the full target shift or stays unchanged.

Suppose each stream has variance $s^2$. Every distinct pair has covariance $\rho s^2$. Then $c=\rho$ and $v=\rho+(1-\rho)\sum_i w_i^2$. The covariance matrix for the target and $n$ peers permits $-1/n\le\rho\le1$. For full subtraction,

$$
G_1=\frac{1-p}{\sqrt{(1-\rho)(1+\sum_i w_i^2)}}.
$$

Equal weights give $\sum_i w_i^2=1/n$. Solving $G_1>1$ gives the boundary in Section 1. Unequal weights replace $n$ by $1/\sum_i w_i^2$ in the gain formula. Keep the original covariance feasibility constraint. The affected weight can change when the weights change.

At $p=0$, the critical correlation is $1/(n+1)$. At $p=1$, the contrast loses the entire common shift for every $\rho<1$. At $\rho=1$, full subtraction has zero quiet variance. A standardized score is undefined there.

## 3. Convert signal loss to detection probability

Assume joint Gaussian errors with unchanged covariance under the event. Divide each statistic by its own quiet standard deviation. For a two-sided test with false-alert probability $\alpha$, let $k=\Phi^{-1}(1-\alpha/2)$ and $u=|\delta|/s$. Here $\Phi$ and $\phi$ denote the standard normal distribution and density.

$$
P(u)=\Phi(-k-u)+\Phi(u-k),\qquad
P'(u)=\phi(k-u)-\phi(k+u)>0\quad (u>0).
$$

The inequality holds because $|k-u|<k+u$. The individual test has power $P(u)$. The contrast has power $P(uG_b)$. Both have the same quiet rejection probability. The shift magnitude controls the size of the benefit. It does not move the boundary under these assumptions. A change in variance or tail shape can invalidate this ordering.

### Example with four peers

The individual test detects a two-standard-deviation shift with probability 51.60% at $\alpha=0.05$. The table gives detection probabilities after full subtraction.

| Affected peers | Signal retained | Critical correlation | At 0 | At 0.50 | At 0.90 |
|---:|---:|---:|---:|---:|---:|
| 0 | 100% | 0.20 | 43.22% | 71.56% | 99.99% |
| 1 | 75% | 0.55 | 26.87% | 47.51% | 98.88% |
| 2 | 50% | 0.80 | 14.55% | 24.41% | 80.74% |
| 3 | 25% | 0.95 | 7.32% | 9.69% | 29.30% |
| 4 | 0% | Unattainable | 5.00% | 5.00% | 5.00% |

### How much weight could help?

For equal weights, $0\le p\le1$ and $0\le\rho<1$, the sign of the derivative of $G_b$ in the interior is the sign of $c-p-b(v-pc)$. Since $v-pc=(1-\rho)/n+\rho(1-p)>0$, the maximizing weight on the unit interval is

$$
b_* = \min\left(1,\max\left(0,\frac{c-p}{v-pc}\right)\right).
$$

With four peers, one affected peer and $\rho=0.50$, this gives $b_*=0.50$. Half subtraction gives 57.94% power. Full subtraction gives 47.51%. Ignoring peers gives 51.60%. The best weight requires knowledge of the event. This is an idealized upper bound for this family of contrasts. Selecting the weight from the observed outcome would invalidate a prospective test.

For any fixed positive weight and $p=1$, the squared denominator exceeds the squared numerator by $(1-\rho)b[2-b(1-1/n)]>0$. No fixed positive weight improves every event class.

## 4. What carries over to a sequence?

### Exact cancellation

For any common time sequence $a_t$, the unscaled relative statistic obeys

$$
(X_t+a_t)-\sum_i w_i(Y_{it}+a_t)=X_t-\sum_i w_iY_{it}.
$$

If the initial state and report schedule are the same, every deterministic detector that sees only this contrast follows the same path in the two cases. This statement does not require Gaussian noise. For partial participation, a common shift shape contributes $(1-p)a_t$ when the affected weight stays fixed.

The vessel pilot uses identical linear filters, noise parameters and report times. The same additive trajectory change produces the same innovation change in each affected stream. The paired test verifies this for zero through four affected peers. The pilot divides by $\sqrt{1.25}$. That factor assumes independent unit-variance errors. Its six-report alert rates cannot be read from the single-observation table.

### A fixed sequence with a known shift shape

Suppose all streams share temporal covariance $K$ after division by $s$, with $K$ positive definite. Assume every cross-stream covariance equals its contemporaneous correlation times $K$. Let $h$ be the target mean-shift vector in standardized units. Let the peer mean shift be $ph$. The squared separation for a known Gaussian shift is $h^T K^{-1}h$. The contrast has covariance $(1-2bc+b^2v)K$ and shift $(1-bp)h$. Substitution multiplies squared separation by $G_b^2$. Equivalently, projecting onto $K^{-1}h$ reduces the comparison to Section 3.

This extension assumes a fixed observation window and a known direction of change. A detector with an unknown change time, changing peers, delayed propagation or different temporal covariance needs its own calibrated comparison. The county regional prior changes prior odds. It does not subtract observations. These formulas do not predict its detection rate.

### Limits on cause identification

Two different causes can generate the same probability law for the full observed history. Every decision rule using that history then has the same output distribution under both causes. No threshold separates them. A second failure is avoidable. Distinct full histories can become identical after peer subtraction. Retaining the original observation preserves information that the contrast discards.

## 5. Implications for the proposed experiment

Estimate quiet covariance on separate controls. Use the errors that enter the detector. Sensor noise and forecast errors need not have the same correlation. Treat the affected fraction as a known intervention label during analysis only. Report the response to isolated events, shared events and shared faults separately. Keep the original detector as the comparison. Test the joint rule at a matched exposure budget.

The numerical grid contains 1,025 analytical cases. It uses 2, 4, 6, 8 and 16 peers, each feasible affected count, five correlations and five shift sizes. The code and tests accompany this note. No new test outcomes were used.

**Mathematical references.** [Penn State, STAT 505, Lesson 4](https://online.stat.psu.edu/stat505/Lesson04) gives the Gaussian linear combination rule. [NIST, Standard Normal Distribution](https://www.itl.nist.gov/div898/handbook/eda/section3/eda3671.htm) gives the normal distribution convention. The boundary and examples above follow from the stated model.
