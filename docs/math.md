# The maths

The vehicle finds its way with one camera and no GPS.

## The camera

A point $(X,Y,Z)$ in front of the camera lands on the pixel

$$u = f_x\frac{X}{Z}+c_x, \qquad v = f_y\frac{Y}{Z}+c_y$$

Calibration with a chessboard finds $f_x, f_y, c_x, c_y$ and the lens distortion.

## Movement from two pictures

The same corner in two pictures satisfies the epipolar constraint

$$\mathbf x_2^{T} E\,\mathbf x_1 = 0, \qquad E = [\mathbf t]_\times R$$

From enough corners follow the turn $R$ and the direction $\mathbf t$ of the movement. **Not its length:** a small step in a small room looks like a large step in a large one. One camera alone never knows the scale.

## Tidying up (bundle adjustment)

Camera positions and map points are moved together until the points land where they were seen:

$$\min \sum_{i,j}\rho\left(\left\|\mathbf u_{ij}-\pi(R_i\mathbf X_j+\mathbf t_i)\right\|^2\right)$$

$\rho$ limits the influence of wrong matches. Recognising a place again (loop closing) removes the drift that has built up.

## Judging the path

Because the scale is unknown, the estimated path is first moved, turned and scaled to fit the true one as well as possible (Umeyama), and then

$$\text{ATE} = \sqrt{\frac1n\sum_i\left\|\mathbf p_i^{true}-s\,(R\,\mathbf p_i^{est}+\mathbf t)\right\|^2}$$

That is fair for comparing shapes, but it hides scale errors. A robot that drives needs another source for the scale, such as its wheels.

## Driving

$$\dot x = v\cos\theta, \quad \dot y = v\sin\theta, \quad \dot\theta=\omega$$

References: C. Campos and others, [ORB-SLAM3](https://arxiv.org/abs/2007.11898), 2021. S. Umeyama, 1991. R. Hartley and A. Zisserman, *Multiple View Geometry*.
