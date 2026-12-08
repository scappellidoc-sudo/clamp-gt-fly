import numpy as np
import pytest

from flystate.data import Connectome
from flystate import engine, state


def two_neurons(k):
    return Connectome(np.array([1, 2]), np.array([0], np.int32), np.array([1], np.int32), np.array([k], np.float32))


def test_silent_network_stays_at_rest():
    r = engine.Network(two_neurons(100)).run(3, 100.0)
    assert len(r.t) == 0


def test_same_seed_same_spikes():
    net = engine.Network(two_neurons(60))
    s = [engine.Stimulus(np.array([0]), 300.0)]
    a, b = net.run(2, 200.0, s, seed=7), net.run(2, 200.0, s, seed=7)
    assert np.array_equal(a.t, b.t) and np.array_equal(a.idx, b.idx)


def test_rate_per_trial_sweep():
    net = engine.Network(two_neurons(0))
    r = net.run(3, 1000.0, [engine.Stimulus(np.array([0]), np.array([0.0, 50.0, 200.0]))], seed=1)
    rate = r.rates([0])[:, 0]
    assert rate[0] == 0 and 30 < rate[1] < 70 and 150 < rate[2] < 230


def test_stimulus_onset_is_respected():
    r = engine.Network(two_neurons(0)).run(1, 400.0, [engine.Stimulus(np.array([0]), 500.0, t_on=200.0)], seed=2)
    assert r.t.min() >= 200.0


def test_inhibition_and_threshold_shift():
    net = engine.Network(two_neurons(40))
    stim = [engine.Stimulus(np.array([0]), 200.0)]
    base = net.run(20, 500.0, stim, seed=3).rates([1]).mean()
    easier = net.run(20, 500.0, stim, engine.StateArrays(dv_th=np.array([0.0, -3.0])), seed=3).rates([1]).mean()
    muted = net.run(20, 500.0, stim, engine.StateArrays(out_gain=np.array([0.0, 1.0])), seed=3).rates([1]).mean()
    assert easier > base > muted == 0


def test_hill():
    assert state.hill(0, 5) == 0
    assert state.hill(5, 5) == pytest.approx(0.5)
    assert state.hill(1e6, 5) == pytest.approx(1.0)


def test_matches_brian2_spike_for_spike():
    """Feed the presynaptic spikes of our run into Brian2 and compare the postsynaptic spike train."""
    b2 = pytest.importorskip("brian2")
    from brian2 import NeuronGroup, SpikeGeneratorGroup, Synapses, SpikeMonitor, Network, ms, mV, prefs
    from textwrap import dedent
    prefs.codegen.target = "numpy"
    k = 120
    r = engine.Network(two_neurons(k)).run(1, 300.0, [engine.Stimulus(np.array([0]), 400.0)], seed=3)
    pre_t = np.sort(r.t[r.idx == 0]) - 0.1   # our time stamp is the end of the step
    ours = np.sort(r.t[r.idx == 1]) - 0.1
    P = engine.DEFAULTS
    eqs = dedent("""
        dv/dt = (v_0 - v + g) / t_mbr : volt (unless refractory)
        dg/dt = -g / tau : volt (unless refractory)
        rfc : second
    """)
    ns = dict(v_0=P["v_0"] * mV, v_th=P["v_th"] * mV, v_rst=P["v_rst"] * mV, t_mbr=P["t_mbr"] * ms, tau=P["tau"] * ms)
    neu = NeuronGroup(1, eqs, method="linear", threshold="v > v_th", reset="v = v_rst; g = 0*mV", refractory="rfc", namespace=ns)
    neu.v, neu.g, neu.rfc = ns["v_0"], 0 * mV, P["t_rfc"] * ms
    gen = SpikeGeneratorGroup(1, np.zeros(len(pre_t), int), pre_t * ms)
    syn = Synapses(gen, neu, "w : volt", on_pre="g += w", delay=P["t_dly"] * ms)
    syn.connect()
    syn.w = k * P["w_syn"] * mV
    mon = SpikeMonitor(neu)
    Network(neu, gen, syn, mon).run(300 * ms)
    assert np.allclose(np.asarray(mon.t / ms), ours, atol=0.05)


def test_sparse_and_dense_give_the_same_spikes():
    rng = np.random.default_rng(0)
    N, E = 300, 6000
    pre, post = rng.integers(0, N, E), rng.integers(0, N, E)
    m = pre != post
    pairs = np.unique(np.c_[pre[m], post[m]], axis=0)
    w = rng.integers(5, 40, len(pairs)) * np.where(rng.random(len(pairs)) < 0.7, 1, -1)
    con = Connectome(np.arange(N), pairs[:, 0].astype(np.int32), pairs[:, 1].astype(np.int32), w.astype(np.float32))
    net = engine.Network(con)
    stim = [engine.Stimulus(np.arange(20), np.array([50.0, 150.0]), t_on=20.0)]
    sa = engine.StateArrays(drive_hz=np.r_[np.zeros(290), np.full(10, 30.0)], dv_th=-rng.random(N) * 2,
                            out_gain=1 + rng.random(N) * 0.5)
    a = net.run(2, 300.0, stim, sa, seed=5)
    b = net.run_dense(2, 300.0, stim, sa, seed=5)
    ka = np.lexsort((a.idx, a.trial, a.t)); kb = np.lexsort((b.idx, b.trial, b.t))
    assert len(a.t) > 500
    assert np.array_equal(a.idx[ka], b.idx[kb]) and np.array_equal(a.trial[ka], b.trial[kb])
    assert np.allclose(a.t[ka], b.t[kb])
