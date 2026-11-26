#!/usr/bin/env python3
"""Bake a municipality-clipped, bit-packed ESA WorldCover tree-coverage mask.
Requires numpy, rasterio and shapely. All input files are local; no runtime GIS API.
"""
from argparse import ArgumentParser
from gzip import open as gzopen
import hashlib
import json
import math
from pathlib import Path
import struct

import numpy as np
import rasterio
from rasterio.windows import Window
from shapely import contains_xy
from shapely.geometry import Polygon
from shapely.ops import unary_union

ORIGIN=(129.211,35.832)
MX=111320*math.cos(math.radians(ORIGIN[1]))
MY=111132
CELL=24
TILES=('N33E126','N33E129','N36E126','N36E129')
TILE_PREFIX='ESA_WorldCover_10m_2021_v200_'
DATASET='https://doi.org/10.5281/zenodo.7254221'


def read_json(path):
    opener=gzopen if path.suffix=='.gz' else open
    with opener(path,'rt',encoding='utf-8') as f:
        return json.load(f)


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def find_tile(directory,key):
    files=[directory/f'{TILE_PREFIX}{key}_Map.tif',directory/f'{key}.tif']
    for p in files:
        if p.is_file():
            return p
    raise FileNotFoundError('/'.join(map(str,files)))


def mask_for(source,tiles):
    bounds=unary_union([Polygon(p[0],p[1:]).buffer(0) for p in source['polygons']])
    x0,y0=(math.floor(v/CELL)*CELL for v in bounds.bounds[:2])
    nx,ny=(math.ceil((v-start)/CELL) for v,start in zip(bounds.bounds[2:],(x0,y0)))
    xs=x0+(np.arange(nx)+.5)*CELL
    ys=y0+(np.arange(ny)+.5)*CELL
    inside=contains_xy(bounds,xs[None,:],ys[:,None])
    lon=ORIGIN[0]+xs/MX
    lat=ORIGIN[1]+ys/MY
    classes=np.zeros((ny,nx),dtype='uint8')
    coverage=np.zeros((ny,nx),dtype=bool)
    tile_info={}
    for key in TILES:
        path=find_tile(tiles,key)
        with rasterio.open(path) as r:
            if r.crs.to_epsg()!=4326 or r.width!=36000 or r.height!=36000:
                raise ValueError(f'Unexpected WorldCover layout: {path}')
            xx=np.flatnonzero((lon>=r.bounds.left)&(lon<r.bounds.right))
            yy=np.flatnonzero((lat>=r.bounds.bottom)&(lat<r.bounds.top))
            if xx.size and yy.size:
                cols=np.floor((lon[xx]-r.bounds.left)/r.res[0]).astype(int)
                rows=np.floor((r.bounds.top-lat[yy])/r.res[1]).astype(int)
                win=Window(cols.min(),rows.min(),cols.max()-cols.min()+1,rows.max()-rows.min()+1)
                raster=r.read(1,window=win)
                classes[np.ix_(yy,xx)]=raster[(rows-rows.min())[:,None],(cols-cols.min())[None,:]]
                coverage[np.ix_(yy,xx)]=True
        tile_info[key]={'bytes':path.stat().st_size,'sha256':digest(path)}
    if not coverage[inside].all():
        raise ValueError('WorldCover tiles do not cover the whole municipality')
    # Keep the nearest 10 m WorldCover class at each 24 m model cell centre.
    # Crop holes and their fill to precisely the same original city boundary.
    return (classes==10)&inside, inside, (x0,y0),tile_info,bounds


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--region',type=Path,required=True)
    parser.add_argument('--tiles',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--manifest',type=Path,required=True)
    args=parser.parse_args()
    source=read_json(args.region)
    if source['boundaryCode']!='47130':
        raise ValueError('This script requires Gyeongju boundary code 47130')
    mask,inside,(x0,y0),tile_info,bounds=mask_for(source,args.tiles)
    g=source['grid']
    heights=np.rint(np.array(g['heights'])*10)
    if np.any(heights>32767) or np.any(heights< -32768):
        raise ValueError('DSM decimetres do not fit int16')
    rows,cols=mask.shape
    grid_rows,grid_cols=heights.shape
    header=struct.pack('<4s12i',b'GFOR',1,cols,rows,x0,y0,CELL,
                       g['x'],g['y'],grid_cols,grid_rows,g['step'],int(mask.sum()))
    bits=np.packbits(mask,bitorder='little').tobytes()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_bytes(header+bits+heights.astype('<i2').tobytes())
    report={
        'boundaryCode':'47130','dataset':'ESA WorldCover 2021 v200','doi':DATASET,'license':'CC-BY-4.0',
        'class':10,'className':'Tree Cover','inputGridMetresApprox':10,'displayCellMetres':CELL,
        'sourceCoverage':'Complete for the project municipality mask',
        'sourceTiles':tile_info,'regionSha256':digest(args.region),
        'originLonLat':ORIGIN,'extentMetres':[x0,y0,x0+cols*CELL,y0+rows*CELL],
        'insideCells':int(inside.sum()),'treeCoverCells':int(mask.sum()),
        'classifiedAreaKm2':round(float(mask.sum())*CELL*CELL/1.e6,3),
        'boundaryAreaKm2':round(bounds.area/1.e6,3),
        'cellsBySector':{
            name:int(mask[sy,sx].sum()) for name,sy,sx in [
                ('NW',slice(rows//2,None),slice(0,cols//2)),
                ('NE',slice(rows//2,None),slice(cols//2,None)),
                ('SW',slice(0,rows//2),slice(0,cols//2)),
                ('SE',slice(0,rows//2),slice(cols//2,None))]},
        'outputBytes':args.output.stat().st_size,'outputSha256':digest(args.output),
        'attribution':'© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium',
    }
    args.manifest.parent.mkdir(parents=True,exist_ok=True)
    args.manifest.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
