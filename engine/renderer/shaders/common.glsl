#version 330
uniform mat4 vp,solar,localSun;
uniform mat3 basis;
uniform vec3 eye;
uniform float lens,tm,sec,storm,dawn,flash,wide;
uniform sampler2D signs;
uniform sampler2D field,letters;
uniform sampler2DShadow shade,actor;
uniform vec3 light,burst;
uniform float rimGain,glint,normalBlend;

#define sun light
const vec3 air=vec3(.757,.868,1.);
const vec3 gold=vec3(1.,.817,.53);
const vec3 ink=vec3(.141,.083,.167);
float sat(float x){return clamp(x,0.,1.);}
float sq(float x){return x*x;}
vec3 ray(vec2 uv){return normalize(basis*vec3((uv*2.-1.)*vec2(.5625,1.)*lens,-1.));}
float noise(vec2 p){return textureLod(field,p,0.).x;}
float hash(vec2 p){
    vec3 q=fract(p.xyx*.1031);q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
vec3 sky(vec3 d){
    float h=d.y;
    vec3 col=mix(vec3(.937,.962,1.),vec3(.183,.618,.995),smoothstep(-.05,.435,h));
    col=mix(col,vec3(.029,.283,.826),smoothstep(.31,.98,h));
    vec2 p=d.xz/max(h,.025);
    float a=noise(p*.107+tm*.0019)*.69+noise(p*.23)*.23+noise(p*.48)*.08;
    col=mix(col,mix(vec3(.796,.883,1.),vec3(1.09,1.074,1.02),smoothstep(.607,.712,a)),
            smoothstep(.605,.632,a)*smoothstep(.045,.16,h)*.86);
    float l=length(d-sun);
    col=mix(col,mix(vec3(1.09,.575,.328),vec3(.375,.32,.697),smoothstep(.08,.58,h)),dawn*.81);
    col=mix(col,vec3(.049,.098,.254)+.185*a,storm);
    return col+(1.-storm)*gold*(.18*exp(-l*2.7)+.96*exp(-l*10.)+1.4*(1.-smoothstep(.059,.061,l)));
}

#scene
