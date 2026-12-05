export const VERTEX_SHADER = "attribute vec2 position;void main(){gl_Position=vec4(position,0.,1.);}";

// Seda procedural: `height` dibuja los pliegues y el resto los ilumina con el color recibido.
export const FRAGMENT_SHADER = `
precision highp float;
uniform vec2 resolution, pointer;
uniform float time;
uniform vec3 color;

float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}

float noise(vec2 p){
  vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}

float height(vec2 p){
  vec2 q=mat2(.80,-.60,.60,.80)*p;
  float w=noise(q*.75+vec2(time*.05,-time*.03));
  float bend=1.35*sin(q.y*1.25+time*.16+w*1.8)+.6*sin(q.y*2.7-time*.11);
  float x=q.x*(1.+.22*sin(q.y*.9+1.))+bend*.42;
  float h=.205*sin(x*5.2+w*1.6)+.075*sin(x*11.3-q.y*1.4+time*.19+w*3.)
    +.022*sin(x*23.+q.y*3.+w*4.)+.09*sin(x*2.1-time*.09);
  vec2 d=p-pointer;
  return h+.035*exp(-dot(d,d)*8.)*sin(length(d)*22.-time*3.5);
}

void main(){
  vec2 uv=gl_FragCoord.xy/resolution,p=(gl_FragCoord.xy-.5*resolution)/resolution.y*1.5;
  float e=.003,h=height(p);
  vec3 n=normalize(vec3(-(height(p+vec2(e,0))-h)/e*.78,-(height(p+vec2(0,e))-h)/e*.78,1.));
  vec3 light=normalize(vec3(-.55,.5,.62)),view=vec3(0,0,1);
  float diffuse=max(dot(n,light),0.);
  float shine=pow(max(dot(reflect(-light,n),view),0.),26.);
  float rim=pow(1.-n.z,2.2);
  vec3 base=color*1.08+.025;
  vec3 result=base*(.07+1.05*pow(diffuse,1.7))+mix(base,vec3(1.,.95,.88),.6)*shine*.38+base*rim*.5;
  result*=1.+.045*sin(gl_FragCoord.x*1.9)*sin(gl_FragCoord.y*1.9);
  result*=.78+.95*smoothstep(-.2,.14,h);
  result*=mix(.22,1.,smoothstep(.02,.74,uv.x+uv.y*.12));
  result*=1.-.45*pow(length(uv-.5),2.2);
  gl_FragColor=vec4(result+(hash(gl_FragCoord.xy+time)-.5)*.025,1.);
}`;
