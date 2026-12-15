# Mathematical foundations of chirp and dechirp processing

## 1. Linear-FM pulse and stretch processing

Let a complex baseband up-chirp be

\[
s_{tx}(t)=\exp(j\pi\mu t^2),\qquad \mu=B/T.
\]

For a stationary point target with round-trip delay \(\tau=2R/c\), the ideal received echo is

\[
s_{rx}(t)=A\,s_{tx}(t-\tau).
\]

Using the reference multiplied by the conjugated echo,

\[
y(t)=s_{tx}(t)s_{rx}^*(t)/A^*
=\exp(j\pi\mu t^2)\exp[-j\pi\mu(t-\tau)^2],
\]

so

\[
y(t)=\exp(-j\pi\mu\tau^2)\exp(j2\pi\mu\tau t).
\]

The quadratic phase cancels. The remaining tone has signed beat frequency

\[
f_b=\mu\tau=\frac{2BR}{cT},
\qquad R=\frac{c f_b}{2\mu}.
\]

Changing the mixer order conjugates the result and reverses the beat-frequency sign. A real receiver also has finite sweep overlap, leakage, windowing, and nonideal phase/frequency references. Stretch processing reduces the bandwidth that must be digitized after mixing; it does not eliminate the need to sample the resulting beat bandwidth.

## 2. FMCW range-Doppler processing

For a sequence of repeated chirps, fast time indexes samples within a sweep and slow time indexes sweeps. A practical processing chain is:

1. Dechirp each received sweep against a synchronized transmit replica.
2. Apply a fast-time window and FFT to estimate beat-frequency/range content.
3. Apply a slow-time window and FFT across sweeps for Doppler.
4. Convert the FFT axes using the actual sample rate, chirp slope, carrier, and chirp repetition interval.

For a monostatic narrowband approximation, Doppler frequency and radial velocity are related by \(f_D\approx2v/\lambda=2vf_c/c\). In a moving-target FMCW system, range and Doppler can both contribute to the observed beat frequency; the simple range conversion is an approximation unless the processing explicitly compensates for coupling and uses the correct up/down-sweep model.

The accompanying Python example uses a synthetic complex-baseband model with moving target delay. It is intended to demonstrate the two-dimensional FFT workflow, not to serve as a calibrated radar design.

## 3. Frank, P3, and P4 polyphase sequences

For a Frank sequence of length \(N=M^2\), with zero-based indices \(p,q\in\{0,\ldots,M-1\}\), one common phase convention is

\[
\phi_{p,q}=\frac{2\pi}{M}pq.
\]

The sequence is flattened in a stated row/column order. Different indexing conventions can produce equivalent sequences with different phase/order presentation.

Common zero-based P3 and P4 phase definitions are

\[
\phi_n^{P3}=\frac{\pi}{N}n^2,
\qquad
\phi_n^{P4}=\frac{\pi}{N}n^2-\pi n,
\quad n=0,\ldots,N-1.
\]

The complex sequence is \(s[n]=e^{j\phi_n}\). A matched filter uses the conjugate time-reversal \(h[n]=s^*[N-1-n]\). The ideal matched-filter response is the aperiodic autocorrelation. Sidelobe levels depend on the sequence, length, pulse shaping, and whether the correlation is periodic or aperiodic.

Coherent integration can provide processing gain when the receiver has adequate timing, frequency, and phase synchronization. A code alone does not guarantee low probability of intercept: detectability also depends on power, bandwidth, dwell time, antenna/pattern, emissions, environment, and the intercept receiver.

## 4. Hyperbolic FM and Doppler time scaling

For an ideal HFM waveform with instantaneous frequency

\[
f(t)=\frac{1}{at+b},
\]

the phase (up to a constant) is

\[
\phi(t)=\frac{2\pi}{a}\ln(at+b).
\]

Under a time-scale factor \(\alpha\),

\[
\phi(\alpha t)
=\frac{2\pi}{a}\ln(\alpha at+b)
=\frac{2\pi}{a}\ln\alpha
+\phi\!\left(t+\frac{b}{a}(\alpha^{-1}-1)\right).
\]

Thus, within the interval where the logarithm is defined, ideal time scaling produces a shifted phase-law replica plus a constant phase rotation. If the shift is instead written as \(\phi(t-\tau_s)\), then

\[
\tau_s=\frac{b}{a}(1-\alpha^{-1}).
\]

This is a phase/time-shift invariance, not a promise that every physical matched-filter output has unchanged amplitude. Finite waveform support, amplitude scaling, propagation loss, noise, and receiver normalization affect the observed peak.

## 5. Ionospheric sounding and group delay

In a simplified, unmagnetized, collisionless plasma model,

\[
n(f,z)=\sqrt{1-\frac{f_p(z)^2}{f^2}},
\]

where \(f_p(z)\) is the local plasma frequency. A frequency-dependent group delay is accumulated along the propagation path. In a simple vertical-path description,

\[
\tau_g(f)=\frac{2}{c}\int_0^{h(f)}\frac{dz}{n_g(f,z)},
\]

where \(n_g\) is the group refractive index (not generally the phase refractive index \(n\)). The virtual height is conventionally derived from group delay as \(h'(f)=c\tau_g(f)/2\). Real ionospheric propagation requires a more complete magneto-ionic and ray-tracing model; virtual height is not necessarily the true reflection altitude.

## 6. Scope and assumptions

All equations above are idealized signal-processing models. They omit or simplify such effects as carrier offset, oscillator phase noise, sample-clock error, antenna response, multipath, clutter, nonlinear propagation, finite-window truncation, and medium-specific constraints. Record those effects explicitly in experiment metadata before interpreting a simulation as evidence about a physical link.
