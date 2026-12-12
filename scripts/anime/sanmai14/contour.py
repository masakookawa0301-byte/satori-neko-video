"""Keep the rounded collar as the camera moves to the water and charcoal."""
import board13 as b
import roast
from contextlib import contextmanager

def point(u,v,h=0,t=0,bend=0,roll=0):
    _,y=old(u,v,h,t,bend,roll)
    return 404+560*u-86*v*v*(1-u)**2,y

old=b.point
@contextmanager
def collar():
    saved=b.point,roast.point
    b.point=roast.point=point
    try:yield
    finally:b.point,roast.point=saved
