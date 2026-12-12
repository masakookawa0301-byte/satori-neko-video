// Small orthographic z-buffer for exposed poses. Local watercolour shading
// follows the anatomy. No video frames or image textures are interpolated.
#include <cmath>
#include <algorithm>
#include <vector>
#include <cstdint>
using namespace std;
struct P {float x,y,z,u,v,w;};
struct RGB {
    float r,g,b;
    RGB operator*(float t) const {return {r*t,g*t,b*t};}
    RGB operator+(RGB c) const {return {r+c.r,g+c.g,b+c.b};}
};
float sat(float v){return min(1.f,max(0.f,v));}
RGB mix(RGB a,RGB b,float q){return a*(1-sat(q))+b*sat(q);}
float band(float x,float d,float blur){return sat((d+blur-abs(x))/blur);}
float oval(float x,float y){return sat((1-x*x-y*y)*7);}
const RGB paper{255,245,219}, pink{252,176,142}, deep{207,99,83}, plum{127,75,122};
RGB paint(int face,float u,float v,float w,float top,float bottom,int flipped){
    float s=flipped?-v:v;
    float wash=sin(u*77+v*14)*sin(v*32+u*22)*3.f+sin(u*26-v*8)*2.5f;
    RGB c;
    if(face==1){
        float p=.48f+s*.51f+.027f*sin(26*u+10*v)+.017f*sin(u*44-11*v);
        c=mix({169,122,188},{227,191,225},p*1.84f);
        c=mix(c,{255,233,211},(p-.47f)*1.95f);
        // Dry brush on dorsal edge and two rows of small, broken scale arcs.
        c=mix(c,plum,.31f*band(s+.876f-.04f*sin(12*u),.028,.018));
        for(int i=0;i<2;i++){
            float d=(s+.38f-i*.30f)*7.f;
            if(abs(d)<1&&u>.115f+.041f*i&&u<.63f-.055f*i)
              c=mix(c,plum,.55f*band(remainderf((u-.16f-i*.041f)*9.1f+.19f*d*d,1.f),.019,.016)*sat((1-abs(d))*6));
        }
        float edge=v>0?bottom:top;
        if(edge>0 && abs(v)>1-.125f*edge)c=mix(c,pink,sat((abs(v)-1+.125f*edge)*80));
        c=mix(c,paper,.91f*(oval((u-.226f)*8.8f,(s+.665f-.034f*sin(u*24))*34)+oval((u-.371f)*53,(s+.627f)*45)));
    }else if(face==2){
        c=mix({246,159,134},{255,212,169},.12f+abs(s)*.87f);
        c=mix(c,deep,.75f*band(v,.018,.015));
        float wave=u+.087f*(1-cos(v*1.61f))-.141f;
        float d=remainderf(wave*10,1.f);
        c=mix(c,paper,.85f*band(d,.024,.025)*sat(abs(v)*34-1));
        c=mix(c,deep,.49f*band(d-.058f,.012,.018)*sat(abs(v)*27));
    }else if(face==3){
        c=mix({255,209,167},{226,125,103},w);
        float q=abs(v)+.34f*(w-.4f)*(w-.4f);
        c=mix(c,paper,.81f*band(remainderf(q*4.2f,1.f),.025,.029));
        c=mix(c,deep,.88f*oval(v*5,(w-.08f)*4));
    }else{
        c=mix({255,211,153},{223,119,109},w);
        c=mix(c,paper,.7f*band(remainderf((u-.036f*w)*10,1.f),.028,.027));
        c=mix(c,paper,.7f*band(w-.16f,.024,.02));
    }
    return c+RGB{wash,wash,wash};
}
extern "C" void render_mesh(const P* pts,const int* idx,int triangles,int W,int H,int flip,float low,float high,uint8_t* dst){
    int N=W*H;
    vector<float> depths(N,-10000);
    vector<int> faces(N);
    for(int f=0;f<triangles;f++,idx+=4){
        P a=pts[idx[0]],b=pts[idx[1]],c=pts[idx[2]];
        float dx=b.x-a.x,dy=b.y-a.y,ex=c.x-a.x,ey=c.y-a.y;
        float det=dx*ey-dy*ex;
        if(abs(det)<1e-6)continue;
        int x0=max(0,(int)floor(min({a.x,b.x,c.x}))),x1=min(W-1,(int)ceil(max({a.x,b.x,c.x})));
        int y0=max(0,(int)floor(min({a.y,b.y,c.y}))),y1=min(H-1,(int)ceil(max({a.y,b.y,c.y})));
        for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
            float i=((x-a.x)*ey-(y-a.y)*ex)/det,j=((y-a.y)*dx-(x-a.x)*dy)/det,k=1-i-j;
            if(i<-.0001||j<-.0001||k<-.0001)continue;
            int p=y*W+x;
            float z=a.z*k+b.z*i+c.z*j;
            if(z<depths[p])continue;
            depths[p]=z;faces[p]=idx[3];
            float u=a.u*k+b.u*i+c.u*j,v=a.v*k+b.v*i+c.v*j,w=a.w*k+b.w*i+c.w*j;
            RGB col=paint(idx[3],u,v,w,sat((u-1+high)*45),sat((low-u)*45),flip);
            auto out=dst+4*p;
            out[0]=clamp(col.r,0.f,255.f);out[1]=clamp(col.g,0.f,255.f);out[2]=clamp(col.b,0.f,255.f);out[3]=255;
        }
    }
    // Ink both the silhouette and the creases that separate skin and muscle.
    for(int y=7;y<H-7;y++)for(int x=7;x<W-7;x++){
        int p=y*W+x;
        if(!faces[p])continue;
        bool edge=false,crease=false;
        for(int n:{p-1,p+1,p-W,p+W}){
            if(!faces[n])edge=true;
            else if(faces[p]!=faces[n] || abs(depths[p]-depths[n])>13)crease=true;
        }
        if(!edge && !crease)continue;
        int r=edge?5:3;
        for(int j=-r;j<=r;j++)for(int i=-r;i<=r;i++)if(i*i+j*j<=r*r){
            auto q=dst+4*(p+i+j*W);
            q[0]=edge?78:135;q[1]=edge?46:72;q[2]=edge?51:69;q[3]=255;
        }
    }
}
