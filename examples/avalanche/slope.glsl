uniform float front;
float fractZ(float x){
    return 11.5+.96*sin(.59*x)+.438*sin(1.88*x)+.181*sin(5.2*x)+.076*sin(13.*x);
}
float level(vec2 p){
    float z=p.y,x=p.x;
    float depth=front-z-.063*abs(x)+.83*sin(.81*x)+.36*cos(x*1.58);
    float h=smoothstep(4.59,5.08,tm)*smoothstep(-.49,3.,depth);
    float back=smoothstep(fractZ(x)-.18,fractZ(x)+.19,z);
    float built=1.6+smoothstep(15.,51.,z)*6.7+6.78*smoothstep(45.,68.,z);
    float fins=noise(p*.004)*2.-1.;
    float drift=.35*sin(.75*x+.4*z)+.27*sin(1.3*z)+.3*fins;
    float bump=1.76*exp(-sq((depth-3.5)/4.2));
    vec2 delta=abs(p-vec2(9.6,74.));
    float edge=max(delta.x,delta.y)-.67;
    float bank=15.38+.28*exp(-sq(edge/.49))+.124*sin(5.*p.x+2.*p.y)+.11*fins;
    float settle=mix(built+drift,bank,1.-smoothstep(.0,1.56,edge));
    return h*back*(settle+bump)*(1.-smoothstep(24.,52.,abs(x)));
}

void deform(inout vec3 P,inout vec3 N){
        if(tm>4.58){
            P.y+=level(P.xz);
            vec2 d=vec2(.124,0.);
            N=normalize(N+vec3(level(P.xz-d)-level(P.xz+d),0.,level(P.xz-d.yx)-level(P.xz+d.yx))/.248);
        }
        float side=smoothstep(6.6,15.,abs(P.x));
        P.y+=side*(1.-smoothstep(44.,60.,P.z))*.44*(noise(P.xz*.011)-.51);

}
void paint(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    if(k==20){
                if(P.z>61.&&P.z<125.){
                    float x=P.x;
                    float lane=x< -41.?-78.7:-8.51;
                    float dx=x-lane-.72*sin(P.z*.42);
                    float stepId=floor(P.z*1.42);
                    vec2 mark=vec2(dx-.154*cos(stepId*3.14159),fract(P.z*1.42)-.5);
                    float printDepth=length(mark*vec2(9.61,3.64));
                    float runners=abs(abs(dx-2.8)-.536);
                    col*=1.-vec3(.29,.223,.118)*((1.-smoothstep(.616,1.15,printDepth))+.79*(1.-smoothstep(.026,.085,runners)));
                    col+=.081*exp(-sq((printDepth-1.11)*6.));
                }
                vec2 d=abs(P.xz-vec2(9.6,74.));
                float edge=max(d.x,d.y)-.68;
                col*=mix(vec3(1.),vec3(.51,.694,.916),.76*exp(-max(edge,0.)*4.52));
                col*=mix(vec3(1.),vec3(.558,.737,.957),.58*exp(-sq((front-P.z+1.)/2.1))*smoothstep(4.44,4.76,tm));

    }
    if(k==20&&abs(P.x+41.)<21.&&P.y< -23.)col=mix(vec3(.123,.14,.303),vec3(.548,.409,.431),.22+.42*nl+.28*noise(P.xy*.021)+.1*sin(P.y*.7));
    if(k==20&&P.z< -15.){
        float ice=smoothstep(.27,.57,n.y+.49*(noise(P.xz*.012)-.5));
        col=mix(col,mix(vec3(.228,.298,.515)*(.7+.4*nl),col,ice),smoothstep(15.,43.,-P.z));
    }
    if(k>19){
        vec2 bridge=abs(P.xz-vec2(-41.,94.));
        float dx=bridge.x-9.4*min(round(bridge.x/9.4),2.);
        float pools=exp(-.58*(sq(dx)+sq(bridge.y-2.83)+sq(P.y+18.803)));
        pools+=exp(-.56*dot(P-vec3(-84.26,-6.623,95.626),P-vec3(-84.26,-6.623,95.626)));
        pools+=.65*exp(-2.1*(sq(P.x-4.31)+sq(P.y+10.12)+sq(max(0.,abs(P.z-67.)-13.))));
        col+=vec3(.91,.42,.092)*pools;
    }
    if(k==20){
        vec2 shop=P.xz-vec2(-90.,73.);
        vec2 local=mat2(.925,.38,-.38,.925)*shop+vec2(4.,0.);
        float pools=exp(-sq((abs(local.x)-2.46)*.68)-sq((local.y-1.6)*.493));
        col+=vec3(.877,.39,.066)*pools*dawn;
    }
            if(k==38){
                float toe=1.-smoothstep(-4.90,-4.41,P.y+.07*sin(P.x*5.+P.z));
                col=mix(col,vec3(.83,.896,1.),.3*toe);
                col*=.83+.17*(1.-smoothstep(-3.93,-3.78,P.y));
            }

}
