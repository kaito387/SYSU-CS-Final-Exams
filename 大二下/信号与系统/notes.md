冲激函数：

1. 积分性质：$\langle \delta^{(n)}, f\rangle = (-1)^n\langle \delta, f^{(n)}\rangle$
1. 卷积性质：$\delta'' * f * g = f'' * g = f' * g' = f * g''$

---

$$
Sa(\omega t) = \frac{\sin t}{t}
$$

对于 $Sa(\Omega t)$，频谱是 $\operatorname{rect}(\frac{t}{2\Omega})$。

---

注意角频率和普通频率的区别 $\omega = 2\pi f$，$2\pi\,\text{rad/s} \leftrightarrow 1\,\text{Hz}$。

---

频谱图：就是把一个信号拆分成 $Ae^{j\omega t+\varphi}$ 的形式，然后画出来每个频率对应的幅度大小 $A~(A>0)$ 和相位 $\varphi$。

单边频谱图针对**实信号**。写成 $A_0 + \sum A_k \cos(k\omega_0 + \varphi_k)$ 的形式，其中 $A_k > 0, \omega>0, \varphi\in [0, 2\pi)$。

---

Nyquist Rate vs Nyquist Frequency

```plain
Nyquist Rate = 2 * Given Max Frequency
Given Sampling Rate = 2 * Nyquist Frequency
```

