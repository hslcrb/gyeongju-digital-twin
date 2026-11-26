import type {TerrainWindow} from './terrain-window';

/** Shared city coordinates are preserved; only a committed detail model can replace the regional view. */
export type LayerSpec = {
  asset: string;
  revision: string;
  replacesRegional: boolean;
  range?: number;
  window?: TerrainWindow;
  frameAsset?: boolean;
  frameDirection?: [number, number, number];
  note: string;
};
export type LayerState<T> =
  | {phase: 'regional'}
  | {phase: 'loading'; spec: LayerSpec}
  | {phase: 'ready'; spec: LayerSpec; model: T}
  | {phase: 'error'; spec: LayerSpec; reason: unknown};

export function createLayerController<T>(
  load: (spec: LayerSpec) => Promise<T>,
  render: (state: LayerState<T>) => void,
) {
  let selection = 0;
  const cached = new Map<string, Promise<T>>();
  return {
    async select(spec?: LayerSpec): Promise<void> {
      const token = ++selection;
      if (!spec) {
        render({phase: 'regional'});
        return;
      }

      render({phase: 'loading', spec});
      const key = [spec.asset, spec.revision].join('@');
      let item = cached.get(key);
      if (!item) {
        item = Promise.resolve().then(() => load(spec));
        cached.set(key, item);
        item.catch(() => {
          if (cached.get(key) === item) cached.delete(key);
        });
      }
      try {
        const model = await item;
        if (token === selection) render({phase: 'ready', spec, model});
      } catch (reason) {
        if (token === selection) render({phase: 'error', spec, reason});
      }
    },
  };
}

export function strictGlb(buffer: ArrayBuffer) {
  if (buffer.byteLength < 20) throw new Error('Incomplete GLB header');
  const fields = new DataView(buffer);
  if (fields.getUint32(0, true) !== 0x46546c67
      || fields.getUint32(4, true) !== 2
      || fields.getUint32(8, true) !== buffer.byteLength) {
    throw new Error('Invalid or truncated GLB');
  }
}
