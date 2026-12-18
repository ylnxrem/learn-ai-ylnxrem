import numpy as np
import matplotlib.pyplot as plt


def Logistic(k, L, x0, x):
    # 返回逻辑斯谛函数的函数值
    return L / (1 + np.exp(-k * (x - x0)))


x = np.linspace(-6, 6, 100)

figure, axes = plt.subplots(1, 4)

plot_configs = [
    ("Normal", dict(k=1, L=1, x0=0)),
    ("k=10", dict(k=10, L=1, x0=0)),
    ("L=10", dict(k=1, L=10, x0=0)),
    ("x0=3", dict(k=1, L=1, x0=3)),
]

for i, ax in enumerate(axes):
    ax.plot(x, Logistic(**plot_configs[i][1], x=x))
    ax.set_title(f"{plot_configs[i][0]}")

plt.tight_layout()

plt.show()
