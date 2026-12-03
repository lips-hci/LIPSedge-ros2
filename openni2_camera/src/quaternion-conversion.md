# Rotation matrix → quaternion conversion

This documents the rotation-matrix → quaternion (x, y, z, w) conversion used
by `OpenNI2Driver::publishExtrinsicsTf()` (`openni2_driver.cpp`) to turn the
driver's `LIPS_STREAM_PROPERTY_EXTRINSIC_TO_COLOR` rotation matrix (queried
via `OpenNI2Device::getDepthToColorExtrinsic()`) into the quaternion published
on `/tf_static`.

## Where it's computed

The conversion itself is not hand-rolled in this codebase - it's delegated to
`tf2::Matrix3x3::getRotation()`:

```cpp
tf2::Matrix3x3 basis(
  rotation[0], rotation[1], rotation[2],
  rotation[3], rotation[4], rotation[5],
  rotation[6], rotation[7], rotation[8]);
tf2::Quaternion q;
basis.getRotation(q);
```

`tf2::Matrix3x3` is adapted from Bullet's `LinearMath`, and `getRotation()`
implements the algorithm below (Shepperd's method). This document exists so
the math can be independently checked (by hand or with `scipy`) against
whatever `/tf_static` actually publishes, without having to read the tf2/
Bullet source.

## The algorithm (Shepperd's method)

Given a row-major 3x3 rotation matrix laid out as

```
R = [ r0  r1  r2 ]     [ r00  r01  r02 ]
    [ r3  r4  r5 ]  =  [ r10  r11  r12 ]
    [ r6  r7  r8 ]     [ r20  r21  r22 ]
```

(this is exactly how `OpenNI2Device::getDepthToColorExtrinsic()`'s
`std::array<double, 9>& rotation` output is laid out):

```
trace = r0 + r4 + r8   // r00 + r11 + r22

if trace > 0:
    s  = sqrt(trace + 1.0) * 2        // s = 4*qw
    qw = 0.25 * s
    qx = (r7 - r5) / s                // (r21 - r12) / s
    qy = (r2 - r6) / s                // (r02 - r20) / s
    qz = (r3 - r1) / s                // (r10 - r01) / s

elif r0 > r4 and r0 > r8:             // r00 is the largest diagonal term
    s  = sqrt(1.0 + r0 - r4 - r8) * 2 // s = 4*qx
    qw = (r7 - r5) / s
    qx = 0.25 * s
    qy = (r1 + r3) / s                // (r01 + r10) / s
    qz = (r2 + r6) / s                // (r02 + r20) / s

elif r4 > r8:                         // r11 is the largest diagonal term
    s  = sqrt(1.0 + r4 - r0 - r8) * 2 // s = 4*qy
    qw = (r2 - r6) / s
    qx = (r1 + r3) / s
    qy = 0.25 * s
    qz = (r5 + r7) / s                // (r12 + r21) / s

else:                                  // r22 is the largest diagonal term
    s  = sqrt(1.0 + r8 - r0 - r4) * 2 // s = 4*qz
    qw = (r3 - r1) / s
    qx = (r2 + r6) / s
    qy = (r5 + r7) / s
    qz = 0.25 * s
```

The branching exists purely for numerical stability - each branch picks
whichever quaternion component is guaranteed to be largest (so the `sqrt(...)`
argument stays safely away from zero) based on the sign of the trace and
which diagonal entry of `R` is largest.

ROS/tf2's output order is `(x, y, z, w)`, i.e. `(qx, qy, qz, qw)` above.

## Independent verification with scipy

Rather than re-deriving the branch logic by hand, the fastest way to check a
specific `R` is with `scipy`, whose `as_quat()` already returns `[x, y, z, w]`
in the same convention ROS/tf2 uses:

```python
from scipy.spatial.transform import Rotation
import numpy as np

R = np.array([[r0, r1, r2],
              [r3, r4, r5],
              [r6, r7, r8]])
q = Rotation.from_matrix(R).as_quat()   # [x, y, z, w] - same convention as ROS
print(q)
```

Feed it the same `R` your `camera(<SN>).yaml` (or a live
`LIPS_STREAM_PROPERTY_EXTRINSIC_TO_COLOR` query) reports, and compare against
what `ros2 topic echo /tf_static` or `ros2 run tf2_ros tf2_echo <color_frame>
<depth_frame>` prints. They should match up to an overall sign (`q` and `-q`
represent the same rotation).

## Related

- `OpenNI2Device::getDepthToColorExtrinsic()` (`openni2_device.h`/`.cpp`) -
  where the raw rotation/translation come from (driver's
  `LIPS_STREAM_PROPERTY_EXTRINSIC_TO_COLOR`, translation in millimeters).
- `OpenNI2Driver::publishExtrinsicsTf()` (`openni2_driver.cpp`) - where this
  conversion is used, plus the mm->m translation conversion and the
  `header.frame_id`/`child_frame_id` direction (color parent, depth child -
  see that function's comments for the derivation).
