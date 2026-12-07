import numpy as np
from jrm3d.io import split_stereo
from jrm3d.planes import orientation


def test_split():
    image = np.zeros((10, 20, 3), np.uint8)
    assert split_stereo(image)[0].shape == (10, 10, 3)


def test_horizontal_plane():
    strike, dip, direction = orientation([0, 0, 1])
    assert abs(dip) < 1e-9

