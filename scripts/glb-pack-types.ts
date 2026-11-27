/** JSON fields actually read/written by the offline packing CLIs.
 * Unused glTF keys survive JSON.parse/stringify without interpretation. */
export type PackAccessor={bufferView:number;byteOffset?:number;count:number;componentType:number;type:string;normalized?:boolean;min?:number[];max?:number[];sparse?:unknown};
export type PackView={buffer:number;byteOffset?:number;byteLength:number;byteStride?:number;target?:number;extensions?:Record<string,unknown>};
export type PackPrimitive={attributes:{POSITION:number;COLOR_0?:number;NORMAL?:number};material?:number;indices?:number};
export type PackNode={name?:string;mesh?:number;children?:number[];extensions?:Record<string,unknown>;translation?:number[];matrix?:number[];rotation?:number[];scale?:number[]};
export type PackDocument={
  nodes:PackNode[];meshes:{name?:string;primitives:PackPrimitive[]}[];
  materials:{name?:string}[];scenes:{nodes:number[]}[];scene?:number;
  accessors:PackAccessor[];bufferViews:PackView[];
  buffers:{byteLength:number;uri?:string;extensions?:Record<string,unknown>}[];
  extensionsUsed?:string[];extensionsRequired?:string[];images?:unknown[];animations?:unknown[];skins?:unknown[];
};
