in vec3 center;
in vec4 settings;
out vec2 st;
flat out vec4 attrs;
flat out vec3 world;
void main(){
    st=vec2(gl_VertexID%2,gl_VertexID/2)*2.-1.;
    attrs=settings;
    world=center;
    gl_Position=vp*vec4(center+basis*vec3(st*settings.x,0.),1.);
}
