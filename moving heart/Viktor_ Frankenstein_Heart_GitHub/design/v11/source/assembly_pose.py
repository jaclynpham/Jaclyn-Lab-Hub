"""Shared assembly pose calculation in world coordinates."""
import math
import numpy as np
from motion import leg_pose,link_matrix,shaft_matrix

def matrix(item,angles):
    side=item.get('side',0)
    t=angles.get(side,0)
    if 'station' in item:
        t+=math.radians(item['phi'])
        st,m=item['station'],item['mirror']
        if item['group']=='Hardware':
            pt=leg_pose(t,m)[item['mesh'][-1]]
            return np.array([[0,0,m,st],[m,0,0,m*pt[0]],[0,1,0,pt[1]],[0,0,0,1.]])
        return link_matrix(item['link'],st,m,t)
    return shaft_matrix(t*item.get('ratio',0),item.get('pivot_z',0))
