import {
  BufferGeometry, Camera, Float32BufferAttribute, FramebufferTexture, GLSL3,
  LinearFilter, Mesh, NoBlending, RawShaderMaterial, Scene, Vector2, Vector4,
  type WebGLRenderer,
} from 'three';

export const edgeAAMaximumPixels = 1_850_000;
export type SpatialAAMode = 'native'|'edge'|'native-budget'|'native-fallback';
export function requestedSpatialAA(search: string) {
  return new URLSearchParams(search).get('aa') === 'edge';
}

const vertex = `
in vec3 position;
void main(){gl_Position=vec4(position,1.0);}
`;

// Input/output is the renderer's already presented display encoding. Colour
// never goes through another tone mapper or transfer function. The contour
// estimate is computed only from this frame, in device-pixel coordinates.
const fragment = `
precision highp float;
precision highp int;
uniform sampler2D frame;
uniform vec2 inverseSize;
uniform ivec2 bounds;
out vec4 outputColor;
const vec3 lumaWeights=vec3(0.299,0.587,0.114);
float luma(vec3 c){return dot(c,lumaWeights);}
vec3 pixel(ivec2 p){return texelFetch(frame,clamp(p,ivec2(0),bounds),0).rgb;}
float diagonal(ivec2 p, int x, int y, vec3 signal){return dot(pixel(p+ivec2(x,y)),signal);}
void main(){
  ivec2 p=ivec2(gl_FragCoord.xy);
  vec4 base=texelFetch(frame,p,0);
  outputColor=base;
  if(any(equal(p,ivec2(0)))||any(equal(p,bounds)))return;
  vec3 north=pixel(p+ivec2(0,1)),south=pixel(p+ivec2(0,-1));
  vec3 east=pixel(p+ivec2(1,0)),west=pixel(p+ivec2(-1,0));
  vec3 signal=lumaWeights;
  float c=luma(base.rgb);
  float n=luma(north),s=luma(south),e=luma(east),w=luma(west);
  float lo=min(c,min(min(n,s),min(e,w))),hi=max(c,max(max(n,s),max(e,w)));
  float span=hi-lo;
  float chromaStrength=1.0;
  if(span<max(0.075,0.155*hi)){
    // A red roof and its green surroundings can have almost identical luma.
    // Only consider large channel differences on such edges; the same
    // direction, coherence, and thin-feature checks below still apply.
    vec3 rgbLo=min(base.rgb,min(min(north,south),min(east,west)));
    vec3 rgbHi=max(base.rgb,max(max(north,south),max(east,west)));
    vec3 rgbSpan=rgbHi-rgbLo;
    if(max(rgbSpan.r,max(rgbSpan.g,rgbSpan.b))<0.19)return;
    signal=rgbSpan.r>=max(rgbSpan.g,rgbSpan.b)?vec3(1.,0.,0.):
      (rgbSpan.g>=rgbSpan.b?vec3(0.,1.,0.):vec3(0.,0.,1.));
    c=dot(base.rgb,signal);n=dot(north,signal);s=dot(south,signal);
    e=dot(east,signal);w=dot(west,signal);span=dot(rgbSpan,signal);
    chromaStrength=0.84;
  }
  vec2 gradient=vec2(e-w,n-s);
  float g=length(gradient);
  if(g<0.32*span)return; // isolated peaks, fine stripes and symmetric thin features
  float ax=abs(gradient.x),ay=abs(gradient.y);
  float skew=min(ax,ay)/max(ax,ay);
  if(skew<0.16)return; // native resolve already keeps axis-aligned signage sharp
  float coherence=abs(diagonal(p,1,1,signal)-diagonal(p,-1,-1,signal))+
      abs(diagonal(p,-1,1,signal)-diagonal(p,1,-1,signal));
  if(coherence<0.48*span)return;
  vec2 tangent=vec2(-gradient.y,gradient.x)/g;
  vec2 uv=gl_FragCoord.xy*inverseSize;
  vec2 stepUV=tangent*(0.69*inverseSize);
  vec3 a=texture(frame,uv-stepUV).rgb,b=texture(frame,uv+stepUV).rgb;
  float la=dot(a,signal),lb=dot(b,signal);
  // Curved corners and thin subpixel lines are not an invitation to blur.
  if(min(la,lb)>c+0.24*span||max(la,lb)<c-0.24*span)return;
  float weight=0.48*chromaStrength*smoothstep(0.15,0.52,skew)*smoothstep(0.075,0.29,span);
  outputColor.rgb=mix(base.rgb,(a+b)*0.5,weight);
}
`;

/** Optional same-frame contour finish. Rendering schemes are never
 * inferred from GPU vendor strings; native remains the default. */
export function createSpatialAA(renderer: WebGLRenderer, enabled: boolean) {
  if(!enabled)return {
    render(source:Scene,view:Camera):SpatialAAMode{renderer.render(source,view);return 'native';},
    dispose(){},
  };
  const size = new Vector2(), logical = new Vector2(), viewport = new Vector4();
  let scene: Scene|undefined, material: RawShaderMaterial|undefined, geometry: BufferGeometry|undefined;
  let frame: FramebufferTexture|undefined;
  let broken = false, verify = true;
  const camera = new Camera();
  function discardFrame(){
    frame?.dispose();frame=undefined;
  }
  function reset(){
    discardFrame();broken=false;verify=true;
  }
  function dispose() {
    discardFrame();geometry?.dispose();material?.dispose();
    scene=undefined;material=undefined;geometry=undefined;
    renderer.domElement.removeEventListener('webglcontextrestored',reset);
  }
  renderer.domElement.addEventListener('webglcontextrestored',reset);
  function ensure(width: number,height: number) {
    if(!material){
      material=new RawShaderMaterial({
        glslVersion:GLSL3,vertexShader:vertex,fragmentShader:fragment,
        uniforms:{
          frame:{value:null},inverseSize:{value:new Vector2()},
          bounds:{value:new Int32Array(2)},
        },
        depthWrite:false,depthTest:false,toneMapped:false,
        blending:NoBlending,
      });
      geometry=new BufferGeometry();
      geometry.setAttribute('position',new Float32BufferAttribute([-1,-1,0,3,-1,0,-1,3,0],3));
      const triangle=new Mesh(geometry,material);
      triangle.frustumCulled=false;scene=new Scene();scene.add(triangle);
    }
    if(!frame||frame.image.width!==width||frame.image.height!==height){
      discardFrame();
      frame=new FramebufferTexture(width,height);
      frame.minFilter=frame.magFilter=LinearFilter;
      material.uniforms.frame.value=frame;
      material.uniforms.inverseSize.value.set(1/width,1/height);
      material.uniforms.bounds.value.set([width-1,height-1]);
      verify=true;
    }
    return frame;
  }
  function render(source: Scene,view: Camera):SpatialAAMode{
    // Always render the city exactly once through its existing renderer first:
    // MSAA, depth, weather, and the established display transfer stay native.
    renderer.render(source,view);
    if(broken)return 'native-fallback';
    if(renderer.getRenderTarget()!==null||renderer.getScissorTest()||renderer.xr.isPresenting)return 'native';
    renderer.getSize(logical);renderer.getViewport(viewport);
    if(viewport.x||viewport.y||viewport.z!==logical.x||viewport.w!==logical.y)return 'native';
    renderer.getDrawingBufferSize(size);
    if(size.x<3||size.y<3||size.x*size.y>edgeAAMaximumPixels||Math.max(size.x,size.y)>renderer.capabilities.maxTextureSize){
      discardFrame();
      return 'native-budget';
    }
    const gl=renderer.getContext();
    if(gl.isContextLost())return 'native-fallback';
    const autoClear=renderer.autoClear;
    let attemptedPresentation=false;
    try{
      const texture=ensure(size.x,size.y);
      renderer.copyFramebufferToTexture(texture);
      if(verify&&gl.getError()!==gl.NO_ERROR)throw Error('default framebuffer copy unavailable');
      renderer.autoClear=false;
      attemptedPresentation=true;
      renderer.render(scene!,camera);
      if(verify){
        const linked=(renderer.properties.get(material!) as {currentProgram?:{program:WebGLProgram}}).currentProgram?.program;
        if(!linked||!gl.getProgramParameter(linked,gl.LINK_STATUS)||gl.getError()!==gl.NO_ERROR)
          throw Error('spatial presentation unavailable');
        verify=false;
      }
      return 'edge';
    }catch{
      broken=true;discardFrame();
      if(attemptedPresentation){
        renderer.autoClear=autoClear;renderer.render(source,view);
      }
      return 'native-fallback';
    }finally{
      renderer.autoClear=autoClear;
    }
  }
  return {render,dispose};
}
