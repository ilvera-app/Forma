"""Learn shared nonlinear feature generators directly from completed observations."""
from __future__ import annotations

import torch
from torch import nn
import torch.nn.functional as F


class Generator(nn.Module):
    """Fit a different set of feature functions in each anonymous context.

    Projection weights and activation curves are themselves network outputs.
    The input width is free, so previously learned axes can become new inputs.
    """

    width = 3
    heads = 4

    def __init__(self):
        super().__init__()
        self.link = nn.Sequential(nn.Linear(13, 20), nn.SiLU(), nn.Linear(20, 15))
        self.warp = nn.Sequential(nn.Linear(18, 32), nn.SiLU(), nn.Linear(32, 3 * self.width * 4))
        self.mix = nn.Linear(self.heads * 2, self.width)
        self.readout = nn.Sequential(nn.Linear(18 + 2 * self.heads + self.width + 2, 32),
                                     nn.SiLU(), nn.Linear(32, 1))
        self.temperature = nn.Parameter(torch.tensor([2., 2., 2., 2.]))

    def forward(self, u, target, previous, raw_width):
        # u [task * output, observations + questions, channels].
        # Only the observation prefix contributes to the generated functions.
        b, m, d = u.shape
        n = target.size(1)
        support = u[:, :n]
        centered = target - target.mean(1, keepdim=True)
        error = target - previous[:, :n].tanh()
        gram = support.mT @ support / n
        joint = support.mT @ (support * centered) / n
        gradient = support.mT @ (support * error) / n
        corr = (support * centered).mean(1)
        delta = (support * error).mean(1)
        i, j = torch.triu_indices(d, d, 1)
        c, v = corr[:, i], corr[:, j]
        k, r = joint[:, i, j], gradient[:, i, j]
        g = gram[:, i, j]
        flags = torch.stack([(i >= raw_width), (j >= raw_width)], -1).float()
        pairs = torch.stack([c, v, c.abs(), v.abs(), k, k.abs(), g, r, r.abs(),
                             delta[:, i], delta[:, j]], -1)
        params = self.link(torch.cat([pairs, flags.expand(b, -1, -1)], -1))
        logits, a, h, aux = params.split([4, 4, 4, 3], -1)
        att = (logits * self.temperature).softmax(1)
        # Each head writes a new direction and a new similarity geometry.
        left = att * a
        right = att * h
        idx = i[None, :, None].expand_as(left)
        weights = u.new_zeros(b, d, self.heads).scatter_add(1, idx, left)
        weights = weights.scatter_add(1, j[None, :, None].expand_as(right), right)
        direction = u @ weights
        pair_signal = (u[:, :, i] * u[:, :, j]) @ (att * k[:, :, None])
        features = torch.cat([direction, pair_signal], -1)
        stats = torch.cat([att.amax(1), att.square().sum(1),
                           (att * k.abs()[:, :, None]).sum(1), aux.mean(1),
                           corr.abs().amax(1, keepdim=True), target.mean(1),
                           error.abs().mean(1)], -1)
        # A hypernetwork synthesizes the nonlinear mapping. There is no
        # vocabulary of operations, discrete operator choice, or trial loop.
        slope, shift, gain = self.warp(stats).view(b, 1, self.width, 3, 4).unbind(3)
        p = self.mix(features)
        latent = (gain * torch.tanh(p[..., None] * slope + shift)).sum(-1)
        latent = torch.tanh(latent + p)
        read = torch.cat([features, latent, previous, previous.tanh(),
                          stats[:, None].expand(-1, m, -1)], -1)
        return latent, self.readout(read)


class GrowingBasis(nn.Module):
    """A variable number of shared generators. No benchmark-specific input dimensions."""

    def __init__(self, depth=0, reuse=True):
        super().__init__()
        self.layers = nn.ModuleList(Generator() for _ in range(depth))
        self.reuse = reuse

    def extend(self):
        self.layers.append(Generator())

    def forward(self, x, z, q, *, trace=False, detach_before=0, erase_latent=False):
        if not len(self.layers):
            raise ValueError("empty representation")
        b, n, d = x.shape
        c = z.size(2)
        raw = torch.cat([x, q], 1).repeat_interleave(c, 0)
        target = z.mT.reshape(b*c, n, 1)
        u = raw
        pred = raw.new_zeros(b*c, raw.size(1), 1)
        outputs = []
        axes = []
        for j, layer in enumerate(self.layers):
            if j < detach_before:
                with torch.no_grad():
                    latent, change = layer(u, target, pred, d)
            else:
                latent, change = layer(u, target, pred, d)
            pred = pred + change
            outputs.append(pred[:, n:, 0].reshape(b, c, -1).mT)
            if trace:
                axes.append(latent.reshape(b, c, -1, layer.width))
            if self.reuse:
                append = torch.zeros_like(latent) if erase_latent else latent
                u = torch.cat([u, append], -1)
        return (outputs, axes) if trace else outputs[-1]
