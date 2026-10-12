#!/usr/bin/env python3
"""Where along the route does the SLAM error grow?

  plot_trajectory_error.py results/<run>/trajectory_final.txt data/videos/kitti06/groundtruth.txt [out.png]

Uses the same Sim(3) alignment as eval_trajectory.py. Draws the route coloured by error, the
error over the distance driven, and the relative error over short stretches: a local error that stays small
while the total error grows means drift, a jump means a lost track or a wrong loop closure.

  plot_trajectory_error.py --self-test     needs no data
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from eval_trajectory import load_est, load_gt, umeyama_sim3


def align(est, gt):
    """Try both places where poses may be missing, as eval_trajectory.py does."""
    n, best = min(len(est), len(gt)), None
    for e, g in ((est[:n], gt[:n]), (est[-n:], gt[-n:])):
        scale, R, t = umeyama_sim3(e, g)
        placed = (scale * (R @ e.T)).T + t
        rmse = np.sqrt(np.mean(np.sum((placed - g) ** 2, axis=1)))
        if best is None or rmse < best[0]:
            best = rmse, placed, g
    return best


def relative_error(placed, gt, travelled, stretch):
    """Error of the movement over each stretch of the route, in percent of its length."""
    at, out = [], []
    for i in range(0, len(gt), 5):
        j = np.searchsorted(travelled, travelled[i] + stretch)
        if j >= len(gt):
            break
        at.append(travelled[i])
        out.append(100 * np.linalg.norm((placed[j] - placed[i]) - (gt[j] - gt[i])) / (travelled[j] - travelled[i]))
    return np.array(at), np.array(out)


def analyse(est, gt, path=None):
    rmse, placed, gt = align(est, gt)
    error = np.linalg.norm(placed - gt, axis=1)
    travelled = np.r_[0, np.cumsum(np.linalg.norm(np.diff(gt, axis=0), axis=1))]
    at, local = relative_error(placed, gt, travelled, travelled[-1] / 12)
    worst = int(error.argmax())
    result = {"rmse_m": rmse, "worst_m": error[worst], "worst_after_m": travelled[worst], "route_m": travelled[-1],
              "median_local_percent": float(np.median(local)), "worst_local_after_m": float(at[local.argmax()])}
    if path:
        a, b = np.argsort(np.ptp(gt, axis=0))[:0:-1]  # the two axes in which the route is widest
        figure, axes = plt.subplots(1, 3, figsize=(13, 4), layout="constrained")
        axes[0].plot(gt[:, a], gt[:, b], "--", color="#191919", lw=1)
        points = axes[0].scatter(placed[:, a], placed[:, b], c=error, s=6, cmap="viridis")
        axes[0].set_aspect("equal", "datalim")
        axes[0].set_title("Route (dashed: true)", loc="left", fontsize=10)
        figure.colorbar(points, ax=axes[0], label="Error (m)")
        axes[1].plot(travelled, error, color="#257de0")
        axes[1].axhline(rmse, color="#9a9a9a", ls="--", lw=1)
        axes[1].set_title("Error (m), dashed: RMS", loc="left", fontsize=10)
        axes[2].plot(at, local, color="#f47230")
        axes[2].set_title("Error of short stretches (%)", loc="left", fontsize=10)
        for axis in axes[1:]:
            axis.set_xlabel("Distance driven (m)")
            axis.set_ylim(0)
            axis.spines[["top", "right"]].set_visible(False)
        figure.savefig(path, dpi=150)
    return result


def self_test():
    """A known loop, turned, shrunk and then damaged at a known place."""
    a = np.linspace(0, 2 * np.pi, 600)
    gt = np.c_[200 * np.cos(a), 0 * a, 90 * np.sin(a)]
    c, s = np.cos(0.7), np.sin(0.7)
    turn = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    assert analyse(0.1 * gt @ turn + 5, gt)["rmse_m"] < 1e-6
    est = gt.copy()
    est[400:] += [25, 0, 0]  # the track jumps here
    result = analyse(est, gt)
    place = np.cumsum(np.linalg.norm(np.diff(gt, axis=0), axis=1))[399]
    stretch = result["route_m"] / 12
    assert place - stretch - 10 <= result["worst_local_after_m"] <= place + 10, result
    print("self-test passed")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif len(sys.argv) in (3, 4):
        for key, value in analyse(load_est(sys.argv[1]), load_gt(sys.argv[2]), sys.argv[3] if len(sys.argv) == 4 else "trajectory-error.png").items():
            print(f"{key:22} {value:.2f}")
    else:
        raise SystemExit(__doc__)
