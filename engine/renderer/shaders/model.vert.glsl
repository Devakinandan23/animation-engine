in vec3 pos,nrm,uv3;
in float kind,seed;
out vec3 P,N,Q;
flat out int k;
flat out float seedValue;
void main(){
    k=int(kind);seedValue=seed;
    P=pos;Q=uv3;N=nrm;
    if(k==20)deform(P,N);
    gl_Position=vp*vec4(P,1.);
}
