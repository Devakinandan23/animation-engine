vec3 expression(vec2 p,vec3 c,float who){
    vec2 q=vec2(abs(p.x),p.y);
    bool mayor=who==4.;
    bool scared=mood==2;
    bool squint=mood==3;
    bool shut=mood==5;
    float side=sign(p.x);
    vec2 delta=q-vec2(.136,-.057);
    float brow=scared?.104:.077;
    float slant=(who==5.||mayor||who==3.)?.025:-.015;
    if(bar(q,vec2(.082,brow-slant),vec2(.207,brow+slant-.016*side))<.016)c=ink;
    if(squint){
        if(abs(abs(delta.y)-(.038-.47*delta.x))<.018&&abs(delta.x)<.074)c=ink;
    }else if(shut){
        if(abs(delta.y+.02-2.*sq(delta.x))<.015&&abs(delta.x)<.07)c=ink;
    }else if(scared||who==6.){
        float r=length(delta);
        if(r<.092)c=ink;
        if(r<.071)c=vec3(1.);
        if(length(delta+vec2(.025*side,-.013))<.028)c=ink;
    }else{
        float y=delta.y+.019*side*delta.x;
        if((length(delta*vec2(1.,.64))<.039&&y<.014)||bar(delta,vec2(-.067,.006),vec2(.067,.016))<.014)c=ink;
    }
    if(squint){
        if(length((p+vec2(0.,.268))*vec2(.72,1.))<.073)c=ink;
        if(length((p+vec2(0.,.268))*vec2(.72,1.))<.055&&abs(p.y+.268)>.009&&mod(q.x+.026,.059)>.012)c=vec3(.99);
    }else if(scared||who==5.){
        float talk=mayor?.026*cos(sec*32.):0.;
        vec2 d=(p+vec2(0.,.273))*vec2(mayor?.67:1.04,1.);
        float r=(who==5.?.04:.08)+talk;
        if(length(d)<r)c=ink;
        if(length(d)<r*.86&&length(d-vec2(0.,-.039))<r*.57)c=vec3(.88,.24,.31);
    }else{
        float h=p.y+(mayor||who==10.?.267:.222)-.179*p.x;
        if(who==3.||who==8.||who==9.){
            if(q.x<.067&&abs(h+2.7*sq(q.x))<.015)c=ink;
        }else{
        if(q.x<.107&&h<.014&&h>3.8*sq(p.x)-.049)c=ink;
        if(q.x<.068&&h<-.003&&h>3.8*sq(p.x)-.029)c=vec3(1.);
    }
    }
    if(mayor||who==5.||who==10.){
        vec2 d=q-vec2(.076,-.169);
        float must=length(vec2(d.x*.61,d.y+.25*d.x+.018*sin(q.x*20.)));
        if(must<(mayor?.043:.036))c=ink+vec3(.112,.051,.035)*smoothstep(.72,.88,fract(q.x*28.));
    }
    if((mayor||who==8.)&&scared&&p.x>.241){
        vec2 d=p-vec2(.302,.019+.046*sin(sec*8.));
        float r=length(d*vec2(1.,.58))+.24*d.y;
        if(r<.047)c=ink;
        if(r<.036)c=vec3(.34,.79,1.);
        if(length(d-vec2(-.008,-.019))<.012)c=vec3(1.);
    }
    return c;
}
vec3 clothes(float who){
    vec3 coal=vec3(.123,.125,.246),blue=vec3(.194,.62,.919),milk=vec3(1.,.964,.886);
    vec3 red=vec3(.959,.109,.145);
    vec3 c=who==3.?vec3(.047,.543,.538):who==4.?blue:who==5.?coal:who==6.||who==7.?milk:
        who==8.?red:who==9.?vec3(.974,.57,.058):who==10.?vec3(.05,.655,.568):vec3(.641,.244,.735);
    if(k==5){
        if(who==4.){
            c=mix(blue,milk,smoothstep(.04,.08,sin(39.*Q.x+3.*Q.z)));
            if(Q.y<.084||abs(Q.y-.89+.46*abs(Q.x))<.029)c=coal;
        }
        else{
            if(Q.y<.129)c=coal;
            if(who==5.||who==6.){
                if(Q.y>.38+2.01*abs(Q.x)&&Q.z>0.)c=who==6.?coal:milk;
                if(abs(Q.x)<.032&&Q.y>.45)c=red;
            }
            if(who==3.&&abs(Q.x)>.188)c=vec3(.18,.216,.349);
            if(who==3.&&abs(abs(Q.x)-.21)<.008&&fract(Q.y*13.)>.28)c=gold;
            if(Q.y>.83&&who>=9.)c=milk;
            if(who==7.&&abs(Q.x)<.175&&abs(Q.y-.35)<.136)c=vec3(.774,.834,.948);
        }
        if(who>=9.)c*=1.+.065*sin(44.*Q.x)*sin(44.*Q.y)+.046*cos(22.*Q.y);
        if(abs(Q.y-.108)<.006&&fract(Q.x*24.)>.29)c=milk;
        if(Q.z>0.){
            if(abs(Q.x)<.015)c=coal;
            if(length(vec2(Q.x-.049,mod(Q.y+.014,.211)-.105))<.032)c=gold;
            if(abs(abs(Q.x)-.212)<.083&&abs(Q.y-.392)<.015)c=ink;
        }
    }else if(k==6){
        if(who==4.)c=mix(blue,milk,step(0.,sin(38.*Q.x+3.*Q.y)));
        if(who==3.){
            c=vec3(.411,.147,.084)+.048*sin(atan(Q.x,Q.z)*18.);
            if(Q.z>.42)c=vec3(.324,.114,.068);
            if(abs(Q.y-.29)<.012)c=gold;
        }
        if(who==12.)c=red+.06*sin(Q.y*86.);
        if(who==10.)c=Q.y<.269?vec3(.88,.514,.119):coal;
        if(who==11.&&Q.y<.34)c=coal;
        if(who==9.)c=vec3(.758,.342,.101);
        if(who==7.)c=milk+.031*sin(81.*Q.x);
    }else if(k==7){
        c=(who==3.)?vec3(.976,.698,.373):milk;
        if(who==4.&&length(Q)<.84&&abs(Q.y-.21)<.018)c=blue;
        if(who==9.)c=vec3(.353,.135,.081);
        if(who==10.)c=coal;
        if(who==11.)c=vec3(.418,.163,.505);
    }
    return c;
}


vec3 beanFace(vec2 p,vec3 c,float who){
    float side=sign(p.x);
    vec2 q=vec2(abs(p.x),p.y);
    vec3 eyeInk=palette[slot+7], lips=palette[slot+8];
    vec2 e=q-vec2(.148,-.014);
    bool worried=mood==2||mood==6;
    float slope=worried?-.38:mood==4?.43:.19;
    if(bar(e,vec2(-.076,.125-.076*slope),vec2(.074,.125+.074*slope))<.015)c=eyeInk;
    if(mood==5||mood==3){
        if(abs((mood==3?abs(e.y):e.y)-.018+.46*e.x)<.014&&abs(e.x)<.07)c=eyeInk;
    }else{
        float d=length(e*vec2(1.,.91));
        if(worried||who==14.||who==15.){
            if(d<.094)c=eyeInk;
            if(d<.071)c=vec3(1.);
        }
        vec2 pupil=e+vec2(.011*side,.008);
        if(length(pupil*vec2(1.,.78))<.047)c=eyeInk;
        if(length(pupil-vec2(-.009*side,.024))<.014)c=vec3(1.);
        if(mood==4||(!worried&&who!=16.)){
            float y=e.y-.018-slope*e.x;
            if(y>0.&&d<.103)c=palette[slot+1];
            if(abs(y)<.014&&abs(e.x)<.093)c=eyeInk;
        }
    }
    if(who==14.){
        if(length((p+vec2(0.,.079))*vec2(.8,1.))<.032)c=lips;
        if(length((p+vec2(0.,.079))*vec2(.8,1.))<.021)c=vec3(.93,.52,.27);
        if(length(vec2(mod(q.x-.007,.038)-.019,q.y+.108+.011*cos(85.*q.x)))<.009&&abs(q.x-.268)<.054)c=vec3(.71,.248,.126);
    }
    if(who==15.&&bar(p,vec2(.005,-.044),vec2(-.013,-.106))<.009)c=lips;
    if(mood==2||mood==3){
        if(length((p+vec2(0.,.199))*vec2(1.,.84))<.061)c=lips;
    }else if(mood==1||mood==5){
        float y=p.y+.17-.065*p.x;
        if(who==14.){
            if(abs(y+.044-4.*q.x*q.x)<.013&&q.x<.108)c=lips;
        }else{
            if(q.x<.143&&y<.014&&y>4.65*q.x*q.x-.084)c=lips;
            if(y<-.009&&y>4.65*q.x*q.x-.059)c=vec3(1.);
        }
    }else if(q.x<.087&&abs(p.y+.195+(mood==6?3.:0.)*q.x*q.x)<.012)c=lips;
    return c;
}
vec3 beanClothes(float who){
    vec3 base=palette[slot+2],trim=palette[slot+3];
    if(k==6){
        if(who==14.)return palette[slot+5]*(.7+.3*smoothstep(.03,.07,abs(sin(atan(Q.x,Q.z)*9.))));
        return palette[slot+4]+vec3(.24,.16,.13)*smoothstep(.15,.43,Q.y)*smoothstep(.13,.5,Q.z);
    }
    if(k==7){
        vec3 c=palette[slot+5]+.16*smoothstep(.05,.4,Q.x);
        if(abs(Q.x+.161)<.06&&Q.z>.27)c=abs(Q.x+.161)>.045?ink:vec3(1.,.94,.76);
        if(abs(Q.y-.288)<.005)c+=.25;
        return c;
    }
    if(who==13.){
        if(Q.z>0.){
            vec2 d=Q.xy-vec2(0.,.701);
            if(length(d)<.145)base=vec3(1.,.92,.74);
            if(length(d)<.124&&abs(d.y+.031)>.012&&abs(d.y+.081)>.008)base=trim;
        }
        if(Q.y<.122)base*=.54;
        if(Q.y>.87&&abs(Q.x)>.21)base=vec3(1.,.89,.69);
    }else if(who==14.){
        base=mix(base,trim,step(0.,sin(29.*Q.y)));
    }else if(who==15.){
        if(abs(Q.x+.68*(Q.y-.88))<.061)base=vec3(.98,.874,.691);
        float sash=abs(Q.x-.52*(Q.y-.55));
        if(sash<.102)base=sash<.079?trim:ink;
        if(Q.y<.175)base=vec3(.708,.255,.128);
        if(Q.y<.15&&abs(Q.x)<.084&&Q.z>0.)base=trim;
    }
    if(who==16.&&(Q.y<.122||Q.y>.9))base=trim;
    return base;
}
