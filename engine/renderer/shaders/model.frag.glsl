in vec3 P,N,Q;
flat in int k;
flat in float seedValue;
uniform vec3 palette[162];
uniform bool trace;
int slot,mood;
float v;
out vec4 color;
uniform vec3 pads[40];
uniform int count;
float bar(vec2 p,vec2 a,vec2 b){
    vec2 d=b-a;
    return length(p-a-d*sat(dot(p-a,d)/dot(d,d)));
}
#costume
vec3 face(vec3 V,vec3 n,float nv){
    vec2 p=Q.xy*vec2(.51,.47);
    vec2 q=vec2(abs(p.x),p.y);
    float mask=smoothstep(.27,.31,p.y+.043*p.x);
    vec3 c=mix(palette[slot+1],vec3(.788,.786,.922),mask);
    float alarm=mood==2?1.:0.;
    c=mix(c,palette[slot+6],.46*exp(-sq((q.x-.285)*11.)-sq((q.y+.132)*19.)));
    float e=sign(p.x);
    float side=p.x<0.?-1.:1.;
    if(v==0.){
        if(abs(p.y+.044)<.077)c=ink;
        if(abs(p.y+.044)<.048)c=vec3(.196,.242,.337);
        if(abs(p.y+.044)<.012)c=vec3(.996,.642,.156);
    }
    if(Q.z>.05){
        if(v>=13.)return beanFace(p,c,v);
        if(v>=3.)return expression(p,c,v);
        vec2 g=q-vec2(.141,-.04);
        if(v==0.){
            float d=length(g*vec2(.89,1.));
            if(d<.139)c=ink;
            if(d<.12)c=vec3(.996,.603,.122)+.227*g.y;
            if(d<.103)c=ink;
            if(d<.091){
                c=mix(vec3(.259,.795,.961),vec3(.117,.392,.682),sat(.42+g.y*5.));
                c+=.23*smoothstep(-.05,.05,-g.y);
                float sh=g.x*side-.44*g.y+.016*sin(4.*tm);
                if(abs(sh+.043)<.019||abs(sh+.001)<.007)c+=vec3(.396,.416,.33);
            }
            if(abs(p.x)<.035&&abs(p.y-.008)<.024)c=ink;
            if(d<.106)c+=.55*exp(-sq((g.x*side-.46*g.y-glint)/.039));
        }
        vec2 center=vec2(.14,-.053);
        vec2 delta=q-center;
        float brow=(v==0.?.111:.073)+.034*alarm;
        float b=bar(q,vec2(.076,brow-.018),vec2(.208,brow+.018*e));
        if(b<.016)c=ink;
        if(alarm>.5){
            float r=length(delta);
            if(r<.09)c=ink;
            if(r<.066)c=vec3(1.);
            if(length(delta+vec2(.017,.002))<.027)c=ink;
            if(length((p+vec2(.015,.254))*vec2(1.,.88))<.096)c=ink;
            if(length((p+vec2(.015,.275))*vec2(1.,1.4))<.059)c=vec3(.94,.31,.397);
        }else{
            float y=delta.y-.015*delta.x;
            if((length(delta*vec2(1.,.60))<.038&&y<.014)||bar(delta,vec2(-.065,.006),vec2(.068,.015))<.014)c=ink;
            if(v==0.){
                float smile=p.y+.232-.18*p.x;
                if(abs(p.x)<.133&&smile<.019&&smile>2.8*p.x*p.x-.066)c=ink;
                if(length(p-vec2(-.13,-.253))<.026)c=ink;
                if(abs(p.x)<.102&&smile<-.002&&smile>2.8*p.x*p.x-.042)c=vec3(1.);
                if(length(p-vec2(.126,-.202))<.023)c=ink;
            }else{
                if(abs(p.y+.243-.89*sq(p.x))<.014&&abs(p.x)<.077)c=ink;
                if(v==2.&&length((q-vec2(.079,-.162))*vec2(.65,1.))<.043)c=vec3(.289,.173,.147);
            }
        }
        if(q.x>.255&&q.x<.335&&abs(q.y+.138+.77*mod(q.x,.032))<.012)c*=.82;
    }
    return c;
}
float shadow(sampler2DShadow s,vec4 u,float spread,float bias){
    vec3 p=.5+.5*u.xyz;p.z-=bias;
    if(any(greaterThan(abs(p.xy-.5),vec2(.498))))return 1.;
    float c=0.;
    for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
        c+=texture(s,p+vec3(vec2(i,j)*spread,0.));
    return mix(c/9.,1.,smoothstep(.425,.497,max(abs(p.x-.5),abs(p.y-.5))));
}
void main(){
    slot=(k>=4&&k<=7||k==17)?9*int(seedValue):0;
    v=(k>=4&&k<=7)?palette[slot].x:seedValue;
    mood=int(palette[slot].y);
    vec3 V=normalize(eye-P),n=normalize(N);
    if(k==3&&gl_FrontFacing)discard;
    if(k==20||k==21||k==25){
        n=normalize(cross(dFdx(P),dFdy(P)));
        if(k==20)n=normalize(mix(n,N,normalBlend));
    }
    float snowShade=0.;
    float dist=length(eye-P);
    float nv=sat(dot(n,V)),nl=dot(n,light);
    float high=pow(sat(dot(normalize(V+light),n)),46.);
    vec3 col=ink;
    float rim=(1.-smoothstep(.08,.38,nv))*smoothstep(-.46,.63,nl+.17*n.y);
    vec3 edge=mix(mix(vec3(.82,.949,1.22),vec3(1.38,1.05,.62),dawn),vec3(.39,.792,1.52),storm);
    // Keep the side key broad across a face even on a steep overhead camera.
    vec3 sideLight=light-V*dot(light,V);
    float sweep=dot(n,normalize(sideLight+vec3(0.,.001,0.)));
    float kicker=smoothstep(.04,.55,-sweep+.26*n.y);
    float line=kicker*(1.-smoothstep(.31+.078*storm,.47+.036*storm,nv));
    vec3 red=vec3(.954,.117,.174);
    vec3 navy=vec3(.126,.157,.292);
    vec3 cream=vec3(1.,.94,.76);
    if(k==3)col=ink;
    else if(k<20){
        if(k==4)col=face(V,n,nv);
        if(k==5){
            col=v==0.?red:v==1.?vec3(.063,.689,.63):vec3(.44,.239,.687);
            float y=Q.y-.44*abs(Q.x);
            if(v==0.){
                if(y>.517)col=navy;
                if(abs(y-.546)<.051||abs(y-.409)<.014)col=cream;
            }else if(Q.y>.58+.80*abs(Q.x))col=cream;
            if(Q.z>0.&&abs(Q.x)<.014)col=ink;
            if(Q.y<.199)col=navy;
            if(Q.y<.056)col=red;
            if(Q.z>0.&&abs(Q.x)<.092&&abs(Q.y-.13)<.056)col=gold;
            if(Q.z>0.&&abs(Q.x)<.053&&abs(Q.y-.13)<.032)col=ink;
            if(Q.y>.859)col=vec3(1.,.58,.075);

            if(Q.z>0.&&length(vec2(Q.x-.17,Q.y-.72))<.057)col=gold;
        }
        if(k==6){
            col=v==0.?red:v==1.?vec3(1.,.603,.184):navy;
            if(length(Q)>.82&&v!=1.)col=cream;
            if(Q.y>.40&&Q.y<.439)col=cream;
        }
        if(k==7){
            col=navy;
            if(abs(Q.y-.257)<.038)col=cream;
            if(abs(Q.y-.257)<.012)col=red;
            if(Q.z>.43&&abs(Q.x)<.079){
                col=red;
                if(abs(Q.x)<.017||abs(Q.y-.251)<.013)col=cream;
            }
        }
        if(k>=5&&k<=7&&v>=3.)col=v>=13.?beanClothes(v):clothes(v);
        if(k==17)col=palette[slot+4];
        if(k==6&&(v==1.||v==5.||v==6.||v==8.)){
            col=v==1.?vec3(.963,.466,.102):vec3(.23,.127,.144);
            float strand=Q.y+.44*sq(Q.x+(v==1.||v==5.?-.24:.24));
            col+=vec3(.236,.15,.074)*(1.-smoothstep(.004,.012,min(abs(strand-.416),abs(strand-.452))))*smoothstep(.21,.335,Q.z);
        }
        if(k==7&&v==2.)col=vec3(.391,.191,.136)+.04*sin(44.*Q.x+18.*Q.z);
        if(k==5&&v==0.&&abs(Q.x)<.224&&Q.y>.282&&Q.y<.815){
            vec2 b=vec2(abs(Q.x),Q.y-.552);
            col=max(b.x/.217,abs(b.y)/.256)>.946?red:cream;
            if(abs(b.y)>.201&&abs(b.y)<.22)col=red;
            b.x=mod(Q.x+.17,.17)-.085;
            if(bar(b,vec2(-.047,.096),vec2(.048,.096))<.024||bar(b,vec2(.048,.096),vec2(-.028,-.107))<.024)col=navy;
        }
        if(k==7&&v==0.&&abs(Q.y-.219)<.009&&fract(atan(Q.x,Q.z)*10.)>.31)col=gold;
        if(k==16)col=red+.056*sin(Q.y*84.);
        if(k==15)col=vec3(.921,.219,.306);
        if(k<=7){
            if(k==4){
                float key=smoothstep(-.49,.32,sweep+.05);
                vec3 shadowTint=mix(vec3(.368,.364,.562),vec3(.432,.302,.459),dawn);
                vec3 keyTint=mix(vec3(1.09,1.016,.93),vec3(1.19,.996,.76),dawn);
                float band=smoothstep(.11,.47,Q.y+.04*Q.x+.05*Q.z);
                col*=mix(shadowTint,keyTint,key)*mix(vec3(1.),vec3(.698,.682,.831),band);
                col+=vec3(.079,.081,.123)*sat(-n.y)*col;
                col=mix(col,ink,1.-smoothstep(.042,.104,nv+.034*Q.y));
            }else{
                col*=mix(vec3(.48,.462,.677),vec3(1.16,1.057,.981),smoothstep(-.63,.43,sweep));
                float stitch=sin(163.*Q.y)*cos(152.*Q.x+44.*Q.z);
                col*=1.+.037*stitch*(1.-smoothstep(3.,10.,dist));
                if(k==5)col*=1.-.25*smoothstep(.73,1.03,Q.y);
            }
            if(k==5&&Q.y>.998)col=ink;
        }
        if(k==8)col=v==2.?vec3(.23,.105,.148):v<0.?vec3(.294,.249,.414):vec3(.153,.136,.273);
        if(k==9){
            col=navy;
            if(Q.y>.041){
                col=red;
                if(abs(Q.x)<.012||abs(Q.z-.871)<.037||abs(Q.z-.963)<.012)col=cream;
                if(abs(Q.x)>.066)col=gold;
            }
            col+=.68*high;
        }
        if(k==10)col=vec3(.284,.098,.093);
        if(k==11)col=v>0.?vec3(1.,.663,.168):vec3(.328,.383,.498);
        if(k==12)col=mod(abs(Q.z),.27)<.048?cream:vec3(1.,.542,.034);
        if(k==13)col=vec3(1.,.985,.919);
        if(k==14)col=mix(vec3(.896,.492,.159),vec3(1.,.798,.38),sat(.51+nl*.51));
        if(k>=8)col=col*(.83+.216*nl)+.21*high*gold+.12*rim*edge;
    }else{
        vec2 st=(P.xz+.48*P.yy)*.027;
        float a=texture(field,st).r;
        float grit=texture(field,st*4.8).b-.5;
        float sh=1.;
        if(k!=21&&k!=43){
            sh=shadow(shade,solar*vec4(P,1.),.00041,.00063);
            if(k==20||k==40||k==41||k==44||k==24)
                sh=min(sh,shadow(actor,localSun*vec4(P,1.),.00156,.00086));
        }
        if(k==20||k==24||k==40||k==43){
            vec3 cool=mix(vec3(.378,.349,.748),vec3(.231,.309,.824),dawn);
            float lit=smoothstep(.035,.476-.224*dawn,nl);
            snowShade=1.-lit*sh;
            col=mix(cool,mix(vec3(1.106,1.011,.888),vec3(1.21,.913,.69),dawn),mix(.044,lit,sh));
            col+=.085*pow(1.-nv,3.)*edge+.064*(a-.5)+.058*grit;
            if(k==24)col*=.85+.15*smoothstep(-.14,.55,n.y);
            if(k==20){
                col+=.102*(a-.5)+.091*grit;
                vec2 flow=vec2(P.x+.58*P.z,P.z)*vec2(.029,.086);
                col-=vec3(.118,.078,.024)*smoothstep(.48,.84,texture(field,flow*.41).r);
                vec2 d=P.xz*18.;
                vec2 f=fract(d)-.5;
                float gleam=hash(floor(d));
                float glow=pow(max(0.,sin(gleam*436.+sec*3.1+V.x*9.+V.z*4.)),6.);
                float star=exp(-19.*dot(f,f))+exp(-min(abs(f.x),abs(f.y))*27.-length(f)*3.);
                if(gleam>.88)col+=star*(glow+.08)*.87*(1.-smoothstep(3.,16.,dist));
            }
            if(k==24)col*=.96+.05*v;
            if(k==40)col=mix(col,vec3(.292,.559,.794),.47+.35*Q.x);
            if(k==43){
                n=normalize(mix(normalize(cross(dFdx(P),dFdy(P))),n,.28));
                nl=dot(n,light);
                col=mix(vec3(.297,.357,.666),vec3(1.17,1.079,.921),smoothstep(-.11,.54,nl+.07*n.y));
                col+=.04*grit+.035*v+.14*edge*pow(1.-nv,3.);
            }
        }
        if(k==21||k==25){
            vec3 rock=mix(vec3(.157,.234,.401),vec3(.465,.54,.67),sat(nl+.24));
            vec3 ice=mix(vec3(.406,.622,.902),vec3(1.08,1.04,1.02),smoothstep(-.21,.66,nl));
            col=mix(rock,ice,smoothstep(.42,.54,n.y+.49*(a-.5)+grit*.38));
            if(k==25)col=rock*(.65+.35*sh);
        }
        if(k==22)col=vec3(.316,.196,.235)*(.66+.39*nl);
        if(k==23)col=mix(vec3(.033,.131,.246),vec3(.085,.462,.421),sat(nl+.16)*sh);
        if(k>=30&&k<40){
            if(k==30)col=vec3(1.,.465,.577);
            if(k==31)col=cream;
            if(k==32)col=vec3(.613,.107,.232);
            if(k==34){
                col=mix(vec3(.135,.167,.355),vec3(.902,.492,.239),sat(.39-Q.y*.36));
                if(abs(Q.z)>.91-.27*sq(Q.y*.52))col=red;
                col+=.15*smoothstep(.42,.6,fract((P.y+P.z)*.67));
            }
            if(k==35)col=navy;
            if(k==36)col=v==0.?red:cream;
            if(k==37)col=mix(navy,cream,texture(letters,vec2(Q.z+.5,.5-Q.y)).r);
            if(k==38){
                vec2 tile=vec2(P.x+P.z,P.y)*vec2(1.58,3.98);
                tile.x+=.5*mod(floor(tile.y),2.);
                vec2 r=abs(fract(tile)-.5);
                col=mix(vec3(.667,.139,.161),vec3(.966,.367,.225),hash(floor(tile)));
                col=mix(col,vec3(.985,.716,.577),smoothstep(.445,.489,max(r.x,r.y)));
            }
            if(k==39){
                col=Q.y>.565?vec3(.197,.136,.214):vec3(.682,.196,.146);
                if(abs(Q.y-.61)<.024)col=gold;
            }
            col*=mix(vec3(.353,.319,.562),vec3(1.31,1.12,.927),(.085+.915*smoothstep(-.12,.68,nl))*sh);
            col+=.036*grit+.18*high*sh;
        }
        if(k==41)col=mix(vec3(.067,.115,.246),vec3(.204,.374,.563),Q.x);
        if(k==42)col=vec3(1.12,1.16,1.19);
        if(k>=44){
            vec3 wood=mix(vec3(.39,.163,.119),vec3(.817,.48,.253),.3+.36*v+.27*a+.07*sin(46.*(P.y+P.x*.08+P.z*.16)));
            if(k==44){
                float grain=P.y+.083*P.z+.02*sin(P.x*5.)+.047*a;
                if(abs(n.y)>.71)grain=P.z+.034*sin(3.*P.x)+.082*a;
                col=wood*(.95+.061*sin(61.*grain)+.043*sin(106.*grain));
            }
            if(k==45)col=navy;
            if(k==46)col=mix(vec3(.998,.462,.056),vec3(1.44,1.198,.596),sat(.58+Q.y));
            if(k==47)col=mix(vec3(.83,.324,.193),vec3(1.,.887,.607),v)*(.96+.09*a+.041*sin(P.y*14.));
            if(k==48||k==65){
                col=mix(vec3(.496,.202,.079),vec3(1.065,.697,.145),smoothstep(-.69,.55,nl));
                if(k==65&&abs(Q.y+.277)>.061){
                    col=mix(vec3(.035,.044,.084),vec3(.29,.34,.409),smoothstep(-.55,.93,nl));
                    col+=.19*pow(sat(n.y),8.)+.16*pow(1.-nv,3.);
                }
                col+=.39*gold*smoothstep(.82,.93,n.y)+.93*high;
                if(abs(abs(Q.y+.277)-.063)<.008&&k==65)col=ink;
                if(v==1.)col*=.73;
                if(nv<.173)col=ink;
            }
            if(k==49)col=mix(vec3(.049,.278,.475),vec3(.11,.779,.86),a)+.15*grit;
            if(k==50||k==51){
                vec2 uv=vec2(Q.x+.5,.5-Q.y);
                uv.y=(uv.y+float(k-50))*.5;
                col=mix(k==50?vec3(.739,.022,.111):vec3(.435,.132,.113),cream,texture(signs,uv).r);
            }
            if(k==52)col=v==1.?vec3(2.66,1.97,.691):vec3(2.,.57,.026);
            if(k==53)col=vec3(1.,.937,.789)+.069*sin(P.x*69.+P.y*26.)+.048*grit;
            if(k==54){
                if(v==2.&&abs(Q.x)<.75&&abs(Q.z)<.33&&Q.y>.19)discard;
                col=red*vec3(.917,.85,1.)+high*.89;
            }
            if(k==57)col=cream;
            if(k==58)col=v==0.?vec3(.899,.286,.073):v==1.?vec3(.236,.575,.564):vec3(.71,.225,.262);
            if(k==59)col=vec3(.053,.565,.619);
            if(k==60)col=mix(vec3(.176,.547,.872),vec3(.964,1.,1.),v*.193+.126)+.14*grit;
            if(k==61)col=mix(vec3(.71,.247,.081),vec3(1.6,.79,.069),.31+.27*cos(12.*sec)+.22*v);
            if(k==72)col=v==0.?vec3(1.8,.114,.044):vec3(1.89,1.63,.98);
            if(k==73)col=mix(vec3(.361,.597,.89),vec3(1.11,1.22,1.27),sat(.63+nl*.44))+.23*high;
            if(k==74){
                float rings=length(Q.xy);
                col=mix(vec3(.969,.678,.376)*(.89+.11*cos(rings*107.)),wood,smoothstep(.132,.156,rings));
            }
            if(k==75)col=mix(vec3(.104,.163,.269),vec3(.124,.482,.49),.59+.24*sin(Q.y*55.));
            if(k==70)col=mix(vec3(.122,.16,.29),vec3(.39,.42,.55),.45+.32*sin(P.y*8.+a*.5)+.28*a);
            if(k==71)col=mix(vec3(.32,.54,.79),vec3(.93,.975,1.03),smoothstep(.19,.6,Q.y))+.09*grit;
            if(k==69){
                col=mix(vec3(.48,.74,.98),vec3(1.13,1.14,1.12),smoothstep(-.2,.82,nl));
                col+=.2*grit;
            }
            if(k==68){
                col=mix(vec3(.56,.722,.95),vec3(1.03,1.028,1.),smoothstep(-.49,.86,nl))+.09*grit;
                if(v==1.)col*=.91+.084*smoothstep(1.52,3.67,Q.y);
            }
            if(k!=72&&k!=73&&k!=71&&k!=69&&k!=46&&k!=52&&k!=61&&k!=68&&k!=48&&k!=65)
                col*=mix(vec3(.378,.339,.529),vec3(1.17,1.059,.929),(.22+.78*smoothstep(-.15,.62,nl))*sh);
            if(k!=48&&k!=65)col+=.067*grit;
        }
        paint(col,k,P,n,nl,a,grit);
    }
    float fog=1.-exp(-mix(.0068,.00153,wide)*max(0.,dist-6.));
    if(k==21)fog=.42+.36*smoothstep(90.,275.,dist);
    if(k>=20&&k!=20&&k!=24&&k!=43){
        col*=mix(vec3(1.),mix(vec3(.76,.727,.911),vec3(1.16,.914,.724),smoothstep(-.17,.48,nl)),dawn);
        col+=.046*(texture(field,(P.xy+P.zy*.62)*.084).r-.5);
    }
    if(k<20&&k!=3){
        col*=mix(vec3(1.),vec3(1.076,.959,.879),dawn);
        col+=vec3(.035,.058,.094)*sat(n.y)*col;
    }
    col*=mix(vec3(1.),k<20?vec3(.66,.745,.972):vec3(.249,.363,.647),storm);
    if(k==46)col+=vec3(1.91,.824,.103)*(.73+.34*dawn+.41*storm);
    if(k==72)col+=vec3(2.42,.77,.1)*(v==1.?1.:.53);
    if(k==34)col+=vec3(1.14,.55,.084)*(.75+.19*dawn);
    if(k==34)col+=vec3(.974,.451,.119)*(.16+.27*dawn+.57*storm)*(.54+.29*sin(P.y*2.+P.x));
    if(k==52)col+=vec3(1.57,.82,.162);
    float radius=length(P-burst);
    float spill=flash*exp(-radius*.174)*(.79+.61*sat(dot(n,normalize(burst-P))));
    col+=vec3(2.61,1.22,.243)*spill*(k==3?.045:k==4?.41:k<20?.66:1.);
    if(k>=4&&k<=16){
        vec3 strip=mix(mix(vec3(1.39,1.159,.758),vec3(1.73,1.051,.419),dawn),vec3(.574,1.23,1.84),storm);
        float intensity=k==4?smoothstep(.081,.16,nv):1.;
        col=mix(col,strip,rimGain*line*intensity*(k==4?.91:k==8?.63:.87));
    }
    vec3 haze=mix(mix(air,vec3(1.,.745,.671),dawn*.69),vec3(.157,.261,.489),storm);
    haze=mix(haze,mix(vec3(.614,.645,1.),vec3(.214,.245,.521),storm),snowShade*.91);
    col=mix(col,haze,mix(fog,1.-exp(-.014*dist),storm));
    if(k==20||k==24){
        col+=snowShade*vec3(-.044,-.026,.065)*dawn;
    }
    if((k==20||k==31||k==44||k==68)&&n.y>.56&&dist<140.){
        float occlusion=0.;
        for(int i=0;i<count;i++){
            vec3 a=pads[2*i],d=pads[2*i+1]-a;
            vec3 delta=P-a;
            if(dot(delta,delta)>5.)continue;
            delta-=d*sat(dot(delta,d)/max(.001,dot(d,d)));
            float r=dot(delta,delta)+2.*sq(delta.y);
            occlusion=max(occlusion,.47*exp(-r*71.)+.32*exp(-r*10.));
        }
        col*=1.-vec3(.98,.891,.61)*occlusion;
    }
    color=vec4(col,dist);
    if(trace){
        color=vec4(0.);
        if(k==4){
            // Label geometry only. Brightness comes from the finished, graded frame.
            bool cheek=Q.y<-.12&&Q.y>-.86&&sweep<-.49&&length(face(V,n,nv))>.6*length(palette[slot+1]);
            color=vec4(palette[slot].z/255.,float(cheek&&nv>.18&&nv<.31),float(cheek&&nv>.51&&nv<.72),1.);
        }
    }
}
