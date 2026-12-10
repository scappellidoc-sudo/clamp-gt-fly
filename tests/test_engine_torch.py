"""The PyTorch engine must reproduce the NumPy engine (and through it Brian2)."""
import numpy as np
import pytest

torch = pytest.importorskip("torch")

from flystate import engine  # noqa: E402
from flystate.data import Connectome  # noqa: E402
from flystate.engine import make_network  # noqa: E402
from flystate.engine_torch import TorchNetwork  # noqa: E402


def random_net(seed=0, N=300, E=6000):
    rng = np.random.default_rng(seed)
    pre, post = rng.integers(0, N, E), rng.integers(0, N, E)
    m = pre != post
    pairs = np.unique(np.c_[pre[m], post[m]], axis=0)
    w = rng.integers(5, 40, len(pairs)) * np.where(rng.random(len(pairs)) < 0.7, 1, -1)
    con = Connectome(np.arange(N), pairs[:, 0].astype(np.int32), pairs[:, 1].astype(np.int32), w.astype(np.float32))
    sa = engine.StateArrays(drive_hz=np.r_[np.zeros(N - 10), np.full(10, 30.0)], dv_th=-rng.random(N) * 2,
                            out_gain=1 + rng.random(N) * 0.5)
    stim = [engine.Stimulus(np.arange(20), np.array([50.0, 150.0]), t_on=20.0)]
    return con, stim, sa


def sorted_spikes(r):
    k = np.lexsort((r.idx, r.trial, r.t))
    return r.t[k], r.trial[k], r.idx[k]


def test_torch_matches_numpy_spike_for_spike():
    con, stim, sa = random_net()
    a = engine.Network(con).run_dense(2, 300.0, stim, sa, seed=5)
    b = TorchNetwork(con, device="cpu").run(2, 300.0, stim, sa, seed=5, rng="numpy")
    ta, ba, ia = sorted_spikes(a)
    tb, bb, ib = sorted_spikes(b)
    assert len(ta) > 500
    assert np.array_equal(ia, ib) and np.array_equal(ba, bb) and np.allclose(ta, tb)


def test_torch_silence_and_onset():
    con, stim, sa = random_net(1)
    sil = np.arange(5)
    a = engine.Network(con).run_dense(2, 200.0, stim, sa, seed=2, silence=sil)
    b = TorchNetwork(con, device="cpu").run(2, 200.0, stim, sa, seed=2, silence=sil, rng="numpy")
    assert np.array_equal(sorted_spikes(a)[2], sorted_spikes(b)[2])
    r = TorchNetwork(con, device="cpu").run(1, 200.0, [engine.Stimulus(np.arange(20), 300.0, t_on=100.0)], seed=3)
    assert r.t.min() >= 100.0


def test_torch_rng_is_reproducible_and_rate_is_right():
    two = Connectome(np.array([1, 2]), np.array([0], np.int32), np.array([1], np.int32), np.array([0], np.float32))
    net = make_network(two, backend="torch", device="cpu")
    s = [engine.Stimulus(np.array([0]), np.array([0.0, 50.0, 200.0]))]
    a, b = net.run(3, 1000.0, s, seed=1), net.run(3, 1000.0, s, seed=1)
    assert np.array_equal(a.t, b.t) and np.array_equal(a.idx, b.idx)
    rate = a.rates([0])[:, 0]
    assert rate[0] == 0 and 30 < rate[1] < 70 and 150 < rate[2] < 230


def test_float64_agrees_with_float32():
    con, stim, sa = random_net(2)
    a = TorchNetwork(con, device="cpu").run(2, 300.0, stim, sa, seed=4, rng="numpy")
    b = TorchNetwork(con, device="cpu", dtype=torch.float64).run(2, 300.0, stim, sa, seed=4, rng="numpy")
    # rounding may flip a rare spike in a chaotic network: require near-identical counts per neuron
    ca = np.bincount(a.idx, minlength=con.n)
    cb = np.bincount(b.idx, minlength=con.n)
    assert abs(len(a.t) - len(b.t)) <= 0.01 * len(a.t)
    assert np.corrcoef(ca, cb)[0, 1] > 0.99
