export interface GalleryStill {
  path: string;
  gitBlob: string;
  bytes: number;
  width: number;
  height: number;
  group: string;
  site: string;
  prefix: string;
  light: 'day' | 'night' | 'any';
}
export interface GalleryCover {
  name: string;
  bytes: number;
  alt: string;
  exactRenderPaths: string[];
}
export interface GalleryManifest {
  sourceCommit: string;
  originalTrackedImageFiles: number;
  regionalPages: number;
  originalBytes: number;
  facilityPortraitCount: number;
  facilityBoards: number;
  inlineCoverCount: number;
  inlineCoverTotalBytes: number;
  covers: GalleryCover[];
  rows: GalleryStill[];
}
